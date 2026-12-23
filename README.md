# brill_postaggers

<!-- agent-hint
covers: what brill_postaggers does, how to install it and how to run it
source: brill_postaggers/__init__.py, setup.py
generated: no
verify: python -c "import re,sys,subprocess as s,textwrap as w; t=open(sys.argv[1]).read(); b=lambda k: ''.join(w.dedent(x) for x in re.findall(r'^ *\x60{3}'+k+r'\n(.*?)^ *\x60{3}',t,re.S|re.M)); f=lambda p: p.stdout+'FAILED'*bool(p.returncode); r=lambda *c: f(s.run(c,capture_output=True,text=True)); sys.exit(r(sys.executable,'-c',b('python'))!=b('text') or any(r('bash','-c',c).split()!=re.sub('(?m)^# ','',o).split() for c,o in re.findall(r'(?m)^(\w.*)\n((?:# .*\n)+)',b('bash'))))" README.md
see: docs/index.md
-->

`brill_postaggers` tags the parts of speech in a sentence with pre-trained [Brill taggers](https://www.nltk.org/api/nltk.tag.brill.html) from NLTK, for 11 languages. The tags are [Universal Dependencies](https://universaldependencies.org/u/pos/) UPOS tags. The models are inside the package, and the one dependency is `nltk`.

## Install

The PyPI name is singular and the import name is plural:

```bash
uv pip install --prerelease=allow brill_postagger
python -m nltk.downloader punkt_tab
```

The second command gets the NLTK tokenizer tables, which tagging a string needs.

## Quickstart

```python
from brill_postaggers import BrillPostagger

tagger = BrillPostagger.from_pretrained("pt")
print(tagger.tag("como está o tempo lá fora?"))
```

```text
[('como', 'SCONJ'), ('está', 'AUX'), ('o', 'DET'), ('tempo', 'NOUN'), ('lá', 'ADV'), ('fora', 'ADV'), ('?', 'PUNCT')]
```

## Documentation

| Page | What you get there |
| :--- | :--- |
| [Index](docs/index.md) | The reading order of all pages |
| [Quickstart](docs/quickstart.md) | Install, load a model, tag a sentence |
| [API](docs/api.md) | The `BrillPostagger` class |
| [Recipes](docs/advanced.md) | Common tasks and errors |
| [Languages](docs/languages.md) | The languages, their models and treebank licences |
| [Training](docs/training.md) | Train a model |

The `examples/` directory has runnable scripts.

## Related projects

- [tugatagger](https://github.com/TigreGotico/tugatagger), a Portuguese part-of-speech tagger.
- [crf_query_xtract](https://github.com/TigreGotico/crf_query_xtract), a CRF query-extraction tagger.

## Licence

`setup.py` declares MIT. The repository has no `LICENSE` file. The treebanks that trained the models have their own licences, and some do not permit commercial use. See [Languages](docs/languages.md#treebanks-and-licences).
