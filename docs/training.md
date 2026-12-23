# Train a model

<!-- agent-hint
covers: how the shipped models are trained and how to train the pooled Portuguese model
source: train/train.py, train/pool.py, .github/workflows/train.yml
generated: no
verify: python -c "import re; t=open('docs/training.md').read(); P=open('train/pool.py').read(); T=open('train/train.py').read(); g=lambda p,s: re.search(p,s)[1]; assert g(r'[r]ules\x60 rules \(default (\d+)\)',t)==g(r'MAX_RULES = (\d+)',P) and g(r'[s]core\x60 \(default (\d+)\)',t)==g(r'MIN_SCORE = (\d+)',P) and int(g(r'[t]akes (\d+) % for training',t))==round(100*float(g(r'len\(corpus\) \* ([\d.]+)',T))) and int(g(r'[t]rains the (\d+) shipped',t))==T.count('Universal(),')+T.count('Universal()\n')"
see: index.md
-->

This page shows how the shipped models are trained, and how to train a Portuguese model on more data.

## Shipped models

`train/train.py` trains the 11 shipped models from the files in `train/res/`. For each language, it shuffles the sentences without a fixed seed, takes 90 % for training and 10 % for a score, and trains n-gram taggers with Brill rules on top (`fntbl37`). It writes `<name>-brill.pkl`. Run it from the `train/` directory, because it reads `res/` with a relative path.

## Pooled Portuguese model

`train/pool.py` trains a Portuguese Brill model on the same pooled corpora and the same train, dev and test parts as the ONNX models of [tugatagger](https://github.com/TigreGotico/tugatagger). The tagger package does not depend on tugatagger. The training script reads `train/data.py` of a tugatagger checkout and imports nothing else from it. The leak guard stays in one place: no test sentence of any dataset is in the training data.

### Data

- The sources, the splits and the leak guard are those of `train/data.py` in tugatagger. UD treebanks come from the release that this file pins. Each dataset has a train, a dev and a test part.
- A token without a single UPOS (a corpus tag that maps to no or to several UPOS values) splits its sentence. Each run of contiguous tagged tokens with at least 2 tokens is one training sentence. A corpus with many split points therefore has more kept sentences than input sentences. The metadata lists the sentences and tokens before and after this step for each dataset. A dataset with no kept token is not a training source: the metadata leaves it out of `treebanks`, `data_terms` and the non-commercial note.
- Scores use the benchmark tokenization (UD syntactic words, such as "de" and "o"), while `BrillPostagger.tag` uses `nltk.word_tokenize`, which keeps "do" as one token.
- The Brill trainer takes no sample weights, so the pool is not balanced by dataset, and `--balance` is an error. The pooled runs are shuffled with the seed.
- The `clean` variant (default) leaves out the corpora with CC BY-NC-ND terms (`cordial-sin`, `cintil`). The `full` variant trains on every source.

### Model

The model is the NLTK chain Default(NOUN), Affix, Unigram, Bigram, Trigram with Brill rules of `fntbl37` on top. The trainer learns at most `--max-rules` rules (default 300), each with a net gain of at least `--min-score` (default 3) on the train part. The dev part chooses the number of rules: the script scores the prefixes of the rule list (1, 2, 4, ..., all) and keeps the one with the best macro dev UPOS. A tie keeps the shorter list.

The `--chain` option sets which part of train each stage learns from:

- `single`: the n-gram chain and the rules learn from all of train. The chain nearly memorises train, so the rules learn from few errors.
- `split`: the chain learns from 2/3 of the shuffled runs and the rules from the last 1/3, so the rules fix real errors of the chain.
- `auto` (default): trains both and keeps the layout with the higher macro dev UPOS. A tie keeps `single`. The metadata gives both scores.

### Run

```bash
git clone https://github.com/TigreGotico/tugatagger tugatagger-src
git -C tugatagger-src checkout <ref>
uv pip install -e .
python train/pool.py --tugatagger tugatagger-src --variant clean --seed 13 --out out
```

`--max-sentences N` cuts each part of each dataset to N sentences, for a smoke test. `--sources` and `--exclude` behave as in tugatagger. `$TUGATAGGER_DIR` replaces `--tugatagger`.

The script writes two files:

- `pt_pool-<variant>-brill.pkl`, the pickled tagger. Load it with `BrillPostagger("out/pt_pool-clean-brill.pkl")`.
- `pt_pool-<variant>-brill.json`, the metadata: the sources, the sentence and token counts of each dataset, the seed, the variant, the NLTK version, the tugatagger ref, the rule counts, the dev and test UPOS of each dataset (with the n-gram baseline), the terms of each source and a note when a source is non-commercial.

The same seed and the same data give the same rules. The pickle that ships as `pt` stays `pt_bosque-ud-brill.pkl` until a release changes the default.

### Run on GitHub

The workflow `.github/workflows/train.yml` runs the tests, checks out tugatagger at the commit in `TUGATAGGER_REF`, trains and uploads the pickle and the JSON as an artifact. It publishes nothing.

- Push a branch named `train-run/brill-<seed>` for the clean variant, or `train-run/brill-<seed>-full` for the full variant.
- Or start it by hand with `workflow_dispatch`, which also takes `exclude` and `max_rules`.
- On a `train-run/brill-*` branch, the branch name sets the seed and the variant, and the dispatch inputs for them do not apply.

A new `TUGATAGGER_REF` can change the splits. Change it only together with a new training run.

---
[← Languages](languages.md) · [Home](index.md)
