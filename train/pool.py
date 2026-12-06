"""Train the Portuguese Brill tagger on the pooled corpora and splits of tugatagger.

    python train/pool.py --tugatagger <checkout of TigreGotico/tugatagger> [--variant clean|full]

The data, the splits and the leak guard come from `train/data.py` of a tugatagger checkout,
so the Brill model and the ONNX models see the same train, dev and test sentences.
The checkout is a training input only: nothing here imports tugatagger at package import time.
"""
import argparse
import importlib.util
import json
import os
import pickle
import random
import sys
import time
from pathlib import Path
from typing import Dict, List, Tuple

import nltk
from nltk.tag.brill import BrillTagger

SEED = 13
# Rule budget of the Brill trainer. A rule must fix at least MIN_SCORE net tag errors on train.
MAX_RULES = 300
MIN_SCORE = 3
NGRAM_BACKOFF = "Default(NOUN) > Affix > Unigram > Bigram > Trigram"

Tagged = List[Tuple[str, str]]


def load_data(checkout):
    """Import `train/data.py` of a tugatagger checkout. Its `train` package name clashes with this directory."""
    checkout = Path(checkout).resolve()
    sys.path.insert(0, str(checkout))
    spec = importlib.util.spec_from_file_location("tugatagger_train_data", checkout / "train" / "data.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def to_tagged(examples) -> Tuple[List[Tagged], int]:
    """Keep sentences whose every token has a UPOS. Returns (sentences, number dropped)."""
    kept = [list(zip(words, tags)) for words, tags in examples if None not in tags]
    return kept, len(examples) - len(kept)


def ngram_tagger(train: List[Tagged]):
    tagger = nltk.DefaultTagger("NOUN")
    tagger = nltk.AffixTagger(train, backoff=tagger)
    for cls in (nltk.UnigramTagger, nltk.BigramTagger, nltk.TrigramTagger):
        tagger = cls(train, backoff=tagger)
    return tagger


def score(tagger, examples) -> float:
    """UPOS accuracy in percent over the tokens that have a gold UPOS."""
    ok = total = 0
    for (words, gold), pred in zip(examples, tagger.tag_sents([w for w, _ in examples])):
        for g, (_, p) in zip(gold, pred):
            if g is not None:
                total += 1
                ok += g == p
    return round(100 * ok / total, 4) if total else 0.0


def macro(scores: Dict[str, float]) -> float:
    return round(sum(scores.values()) / len(scores), 4)


def rule_counts(total: int) -> List[int]:
    """Prefix lengths of the rule list that dev scores compete over."""
    counts = {total}
    k = 1
    while k < total:
        counts.add(k)
        k *= 2
    return sorted(counts)


def train(data, seed: int = SEED, max_rules: int = MAX_RULES, min_score: int = MIN_SCORE):
    """Fit the ngram chain and the Brill rules on the pooled train part, choose the rule count on dev.

    Returns (tagger, report) where report holds the numbers for the metadata file.
    """
    pooled, no_upos = [], {}
    for name in data.sources:
        sents, dropped = to_tagged(data.train[name])
        pooled += sents
        no_upos[name] = dropped
    random.Random(seed).shuffle(pooled)
    start = time.time()
    base = ngram_tagger(pooled)
    trainer = nltk.BrillTaggerTrainer(base, nltk.brill.fntbl37())
    full = trainer.train(pooled, max_rules=max_rules, min_score=min_score)
    rules = full.rules()
    dev = {n: ex for n, ex in data.dev.items() if ex}

    def dev_macro(tagger):
        return macro({n: score(tagger, ex) for n, ex in dev.items()})

    by_count = {k: dev_macro(BrillTagger(base, rules[:k])) for k in rule_counts(len(rules))}
    by_count[0] = dev_macro(base)
    best = max(sorted(by_count), key=lambda k: by_count[k])  # first best: the fewest rules
    tagger = BrillTagger(base, rules[:best])
    report = {"train_sentences": len(pooled), "train_tokens": sum(map(len, pooled)),
              "dropped_no_upos_sentences": no_upos, "rules_trained": len(rules), "rules_kept": best,
              "dev_macro_by_rule_count": {str(k): v for k, v in sorted(by_count.items())},
              "train_seconds": round(time.time() - start, 1)}
    return tagger, base, report


def metadata(mod, data, args, tagger, base, report, ref: str) -> dict:
    in_domain_sources = [n for n in data.sources if data.train[n]]
    test = {n: ex for n, ex in data.test.items() if ex}
    ngram_name = "ngram"
    return {
        "model": f"nltk {nltk.__version__} BrillTaggerTrainer(fntbl37) over {NGRAM_BACKOFF}",
        "trained_on": {
            "ud_release": mod.UD_RELEASE, "treebanks": in_domain_sources, "seed": args.seed,
            "split": "train part of each dataset (train/data.py of tugatagger)",
            "selection": "rule count by macro dev UPOS over the datasets",
            "variant": args.variant, "max_sentences": args.max_sentences, "skipped": data.skipped,
            "datasets": data.rows, "tugatagger_ref": ref, "nltk_version": nltk.__version__,
            "max_rules": args.max_rules, "min_score": args.min_score, "balance": "none", **report},
        "metrics": {
            "upos_dev_macro": macro({n: score(tagger, ex) for n, ex in data.dev.items() if ex}),
            "upos_dev": {n: score(tagger, ex) for n, ex in data.dev.items() if ex},
            "upos_test": {n: {"accuracy": score(tagger, ex), f"{ngram_name}_accuracy": score(base, ex),
                              "in_domain": mod.in_domain(n, in_domain_sources)} for n, ex in test.items()}},
        "data_terms": {n: mod.DATASETS[n].license for n in in_domain_sources},
        "non_commercial_note": (
            f"Trained on data with non-commercial or unverified commercial terms: {', '.join(mod.restricted(in_domain_sources))}. "
            "Check those terms before any commercial use." if mod.restricted(in_domain_sources) else None),
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--tugatagger", default=os.environ.get("TUGATAGGER_DIR"), required="TUGATAGGER_DIR" not in os.environ,
                        help="checkout of TigreGotico/tugatagger (default: $TUGATAGGER_DIR)")
    parser.add_argument("--tugatagger-ref", default=os.environ.get("TUGATAGGER_REF", "unknown"), help="commit of the checkout, for the metadata")
    parser.add_argument("--out", type=Path, default=Path("out"))
    parser.add_argument("--max-rules", type=int, default=MAX_RULES)
    parser.add_argument("--min-score", type=int, default=MIN_SCORE)
    mod_args, _ = parser.parse_known_args(argv)
    mod = load_data(mod_args.tugatagger)
    mod.add_args(parser)
    parser.set_defaults(seed=SEED)
    args = parser.parse_args(argv)

    data = mod.build(mod.chosen(args), args.seed, args.max_sentences)
    for name, why in data.skipped.items():
        print(f"skipped {name}: {why}")
    print(mod.table(data))
    tagger, base, report = train(data, args.seed, args.max_rules, args.min_score)
    meta = metadata(mod, data, args, tagger, base, report, args.tugatagger_ref)
    print(f"rules kept {report['rules_kept']} of {report['rules_trained']}, {report['train_seconds']} s")
    print(f"macro dev UPOS {meta['metrics']['upos_dev_macro']}")
    for name, row in meta["metrics"]["upos_test"].items():
        print(f"test UPOS {name}: {row['accuracy']} (ngram {row['ngram_accuracy']})"
              f"{' (in-domain)' if row['in_domain'] else ''}")

    args.out.mkdir(parents=True, exist_ok=True)
    stem = args.out / f"pt_pool-{args.variant}-brill"
    with open(f"{stem}.pkl", "wb") as f:
        pickle.dump(tagger, f)
    Path(f"{stem}.json").write_text(json.dumps(meta, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"wrote {stem}.pkl and {stem}.json")


if __name__ == "__main__":
    main()
