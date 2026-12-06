# Train the Portuguese model on the pooled corpora

<!-- agent-hint: train/pool.py trains pt_pool-<variant>-brill.pkl with the data and splits of tugatagger; the package never imports tugatagger. -->

`train/pool.py` trains a Portuguese Brill model on the same pooled corpora and the same train, dev and test parts as the ONNX models of [tugatagger](https://github.com/TigreGotico/tugatagger). The tagger package does not depend on tugatagger. The training script reads `train/data.py` of a tugatagger checkout and imports nothing else from it. The leak guard stays in one place: no test sentence of any dataset is in the training data.

## Data

- The sources, the splits and the leak guard are those of `train/data.py` in tugatagger. UD treebanks come from the release that this file pins. Each dataset has a train, a dev and a test part.
- A token without a single UPOS (a corpus tag that maps to no or to several UPOS values) splits its sentence. Each run of contiguous tagged tokens with at least 2 tokens is one training sentence. The metadata lists the sentences and tokens before and after this step for each dataset. A dataset with no kept token is not a training source: the metadata leaves it out of `treebanks`, `data_terms` and the non-commercial note.
- Scores use the benchmark tokenization (UD syntactic words, such as "de" and "o"), while `BrillPostagger.tag` uses `nltk.word_tokenize`, which keeps "do" as one token.
- The Brill trainer takes no sample weights, so the pool is not balanced by dataset, and `--balance` is an error. The pooled runs are shuffled with the seed.
- The `clean` variant (default) leaves out the corpora with CC BY-NC-ND terms (`cordial-sin`, `cintil`). The `full` variant trains on every source.

## Loss from the UPOS filter

Training sentences and tokens of the clean variant, before and after the split at tokens without a single UPOS:

| Dataset | Train sent. | Train tok. | Tok. with UPOS | Kept sent. | Kept tok. |
| :--- | ---: | ---: | ---: | ---: | ---: |
| bosque | 6969 | 171289 | 171289 | 6929 | 171249 |
| gsd | 9608 | 255050 | 255050 | 9608 | 255050 |
| petrogold | 6986 | 197100 | 197100 | 6944 | 197058 |
| porttinari | 5854 | 117270 | 117270 | 5854 | 117270 |
| dantestocks | 3030 | 60733 | 60733 | 3030 | 60733 |
| portjur | 1385 | 70864 | 70864 | 1385 | 70864 |
| alienista | 352 | 9664 | 9664 | 352 | 9664 |
| macmorpho | 41035 | 957710 | 837011 | 120889 | 815706 |
| tycho | 89573 | 1955488 | 1590883 | 256741 | 1532944 |

A kept sentence is a run, so a corpus with many split points has more kept sentences than input sentences.

## Model

The model is the NLTK chain Default(NOUN), Affix, Unigram, Bigram, Trigram with Brill rules of `fntbl37` on top. The trainer learns at most `--max-rules` rules (default 300), each with a net gain of at least `--min-score` (default 3) on the train part. The dev part chooses the number of rules: the script scores the prefixes of the rule list (1, 2, 4, ..., all) and keeps the one with the best macro dev UPOS. A tie keeps the shorter list.

The `--chain` option sets which part of train each stage learns from:

- `single`: the n-gram chain and the rules learn from all of train. The chain nearly memorises train, so the rules learn from few errors.
- `split`: the chain learns from 2/3 of the shuffled runs and the rules from the last 1/3, so the rules fix real errors of the chain.
- `auto` (default): trains both and keeps the layout with the higher macro dev UPOS. A tie keeps `single`. The metadata gives both scores.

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
- On a `train-run/brill-*` branch, the branch name sets the seed and the variant, and the dispatch inputs for them do not apply.

A new `TUGATAGGER_REF` can change the splits. Change it only together with a new training run.
