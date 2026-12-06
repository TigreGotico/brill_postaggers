# Train the Portuguese model on the pooled corpora

<!-- agent-hint: train/pool.py trains pt_pool-<variant>-brill.pkl with the data and splits of tugatagger; the package never imports tugatagger. -->

`train/pool.py` trains a Portuguese Brill model on the same pooled corpora and the same train, dev and test parts as the ONNX models of [tugatagger](https://github.com/TigreGotico/tugatagger). The tagger package does not depend on tugatagger. The training script reads `train/data.py` of a tugatagger checkout and imports nothing else from it. The leak guard stays in one place: no test sentence of any dataset is in the training data.

## Data

- The sources, the splits and the leak guard are those of `train/data.py` in tugatagger. UD treebanks come from the release that this file pins. Each dataset has a train, a dev and a test part.
- A sentence with a token that has no single UPOS is not used for training. Scores count only the tokens that have a gold UPOS.
- The Brill trainer takes no sample weights, so the pool is not balanced by dataset. The pooled sentences are shuffled with the seed.
- The `clean` variant (default) leaves out the corpora with CC BY-NC-ND terms (`cordial-sin`, `cintil`). The `full` variant trains on every source.

## Model

The model is the NLTK chain Default(NOUN), Affix, Unigram, Bigram, Trigram with Brill rules of `fntbl37` on top. The trainer learns at most `--max-rules` rules (default 300), each with a net gain of at least `--min-score` (default 3) on the train part. The dev part chooses the number of rules: the script scores the prefixes of the rule list (1, 2, 4, ..., all) and keeps the one with the best macro dev UPOS. A tie keeps the shorter list.

## Run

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

## Run on GitHub

The workflow `.github/workflows/train.yml` runs the tests, checks out tugatagger at the commit in `TUGATAGGER_REF`, trains and uploads the pickle and the JSON as an artifact. It publishes nothing.

- Push a branch named `train-run/brill-<seed>` for the clean variant, or `train-run/brill-<seed>-full` for the full variant.
- Or start it by hand with `workflow_dispatch`, which also takes `exclude` and `max_rules`.

A new `TUGATAGGER_REF` can change the splits. Change it only together with a new training run.
