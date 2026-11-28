# Brill Postagger

<!-- agent-hint: details are in docs/index.md. -->

`brill_postaggers` is a Python package for part-of-speech tagging. It uses the
Brill tagging algorithm and ships pre-trained models for 11 languages. It
uses the NLTK library for tokenization and tagging.

## Installation

```bash
pip install brill_postagger
```

## Usage

```python
from brill_postaggers import BrillPostagger

# Load the tagger for Portuguese (pt)
tagger = BrillPostagger.from_pretrained("pt")

result = tagger.tag("como está o tempo lá fora?")
print(result)
```

## Documentation

| Page | Contents |
| :--- | :--- |
| [docs/index.md](docs/index.md) | Documentation index |
| [docs/quickstart.md](docs/quickstart.md) | Full walk-through |
| [docs/api.md](docs/api.md) | Class reference |
| [docs/advanced.md](docs/advanced.md) | Recipes and gotchas |
| [docs/languages.md](docs/languages.md) | Supported languages and related projects |

## License

MIT (declared in `setup.py`).
