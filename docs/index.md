# brill_postaggers documentation

<!-- agent-hint
covers: the reading order of the docs and one line for each page
source: docs/
generated: no
verify: diff <(ls docs/*.md | grep -v index.md | xargs -n1 basename | sort) <(grep -o '([a-z0-9-]*\.md)' docs/index.md | tr -d '()' | sort -u)
see: ../README.md
-->

`brill_postaggers` tags the parts of speech in a sentence with pre-trained Brill models for 11 languages.

## Quickstart

```bash
uv pip install --prerelease=allow brill_postagger
```

```python
from brill_postaggers import BrillPostagger

print(BrillPostagger.from_pretrained("en").tagger.tag(["hello", "world"]))
```

```text
[('hello', 'INTJ'), ('world', 'NOUN')]
```

## Pages

| Page | What you get there |
| :--- | :--- |
| [Quickstart](quickstart.md) | Install, load a model, tag a sentence |
| [API](api.md) | The `BrillPostagger` class |
| [Recipes](advanced.md) | Common tasks and errors |
| [Languages](languages.md) | The languages, their models and treebank licences |
| [Training](training.md) | Train a model |
