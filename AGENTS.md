# AGENTS.md

`brill_postaggers` ships NLTK Brill part-of-speech models with one class, `BrillPostagger`.

## Map

- `brill_postaggers/__init__.py`: the class and the `MODELS` map.
- `brill_postaggers/*.pkl`: the pickled models.
- `train/train.py`: trains the shipped models from `train/res/`.
- `train/pool.py`: trains a pooled Portuguese model.
- `examples/`: runnable scripts. `tests/`: the tests.
- `docs/`: start at `docs/index.md`.

## Commands

```bash
uv venv
uv pip install --prerelease=allow -e . pytest
python -m nltk.downloader punkt_tab
.venv/bin/pytest -q tests
```

## Rules

- Construction of a tagger makes no network call (`tests/test_offline.py`).
- A model file is a pickle. Load only files that you trust.
- `brill_postaggers/version.py` belongs to the release workflow. Do not edit it.
- Open pull requests against `dev`.
