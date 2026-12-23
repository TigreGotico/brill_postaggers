import json
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "train"))
import pool  # noqa: E402

SENTS = [
    (["o", "gato", "dorme"], ["DET", "NOUN", "VERB"]),
    (["a", "casa", "grande"], ["DET", "NOUN", "ADJ"]),
    (["o", "cão", "come", "o", "osso"], ["DET", "NOUN", "VERB", "DET", "NOUN"]),
    (["ela", "canta", "bem"], ["PRON", "VERB", "ADV"]),
    (["os", "gatos", "dormem"], ["DET", "NOUN", "VERB"]),
] * 6
BAD = (["x", "y", "z", "w", "v"], ["NOUN", "NOUN", None, "DET", "NOUN"])
EMPTY = (["q", "r"], [None, None])


def fake_data():
    return SimpleNamespace(sources=["a", "b", "c"], train={"a": SENTS[:15] + [BAD], "b": SENTS[15:], "c": [EMPTY]},
                           dev={"a": SENTS[:5], "b": SENTS[5:10]}, test={"a": SENTS[:5], "b": []},
                           rows={"a": {"train_sentences": 16}}, skipped={"c": "no data"})


def fake_mod():
    licenses = {"a": "CC BY 4.0", "b": "Tycho non-commercial", "c": "CC BY-NC-ND 4.0"}
    return SimpleNamespace(UD_RELEASE="r-test", DATASETS={k: SimpleNamespace(license=v) for k, v in licenses.items()},
                           in_domain=lambda name, sources: name in sources, restricted=lambda names: sorted(n for n in names if n in ("b", "c")))


def test_to_tagged_splits_at_tokens_without_upos():
    runs, loss = pool.to_tagged([BAD, (["a", "b", "c"], ["DET", None, "NOUN"]), EMPTY])
    assert runs == [[("x", "NOUN"), ("y", "NOUN")], [("w", "DET"), ("v", "NOUN")]]
    assert loss == {"sentences_in": 3, "tokens_in": 10, "tagged_tokens_in": 6, "sentences_kept": 2, "tokens_kept": 4}


def test_same_seed_gives_same_rules_and_dev_scores():
    first = pool.train(fake_data(), seed=3, max_rules=10, min_score=1)
    second = pool.train(fake_data(), seed=3, max_rules=10, min_score=1)
    assert [str(r) for r in first[0].rules()] == [str(r) for r in second[0].rules()]
    assert first[2]["dev_macro_by_rule_count"] == second[2]["dev_macro_by_rule_count"]
    assert first[2]["train_loss"]["a"]["sentences_kept"] == 17 and first[2]["train_loss"]["c"]["tokens_kept"] == 0


def test_metadata_fields():
    data = fake_data()
    tagger, base, report = pool.train(data, seed=3, max_rules=10, min_score=1)
    args = SimpleNamespace(seed=3, variant="clean", max_sentences=None, max_rules=10, min_score=1)
    meta = pool.metadata(fake_mod(), data, args, tagger, base, report, "abc123")
    trained = meta["trained_on"]
    assert (trained["seed"], trained["variant"], trained["treebanks"], trained["tugatagger_ref"]) == (
        3, "clean", ["a", "b"], "abc123")
    assert trained["skipped"] == {"c": "no data"} and trained["nltk_version"]
    assert meta["metrics"]["upos_dev"].keys() == {"a", "b"}
    assert meta["metrics"]["upos_test"].keys() == {"a"}
    assert meta["data_terms"] == {"a": "CC BY 4.0", "b": "Tycho non-commercial"}
    assert meta["non_commercial_note"].split(": ")[1].split(".")[0] == "b"
    json.dumps(meta)


@pytest.mark.parametrize("chain", ["single", "split"])
def test_chain_layouts_train(chain):
    _, _, report = pool.train(fake_data(), seed=3, max_rules=5, min_score=1, chain=chain)
    assert report["chain"] == chain and list(report["dev_macro_by_chain"]) == [chain]


def test_auto_chain_picks_the_higher_dev_score():
    _, _, report = pool.train(fake_data(), seed=3, max_rules=5, min_score=1)
    scores = report["dev_macro_by_chain"]
    assert scores.keys() == {"single", "split"} and scores[report["chain"]] == max(scores.values())


def test_score_ignores_tokens_without_gold():
    tagger = pool.ngram_tagger([[("o", "DET")]])
    assert pool.score(tagger, [(["o", "zzz"], ["DET", None])]) == 100.0


def test_load_data_reads_the_checkout_file(tmp_path):
    (tmp_path / "train").mkdir()
    (tmp_path / "train" / "data.py").write_text("SEED = 99\n")
    assert pool.load_data(tmp_path).SEED == 99


def test_package_import_does_not_load_tugatagger():
    code = "import sys, brill_postaggers; print([m for m in sys.modules if m.split('.')[0] in ('tugatagger', 'benchmarks')])"
    out = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, check=True).stdout
    assert out.strip() == "[]"
