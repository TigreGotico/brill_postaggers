# API reference

<!-- agent-hint
covers: the members of BrillPostagger and the errors
source: brill_postaggers/__init__.py
generated: no
verify: python -c "import re,sys,subprocess as s,textwrap as w; t=open(sys.argv[1]).read(); b=lambda k: ''.join(w.dedent(x) for x in re.findall(r'^ *\x60{3}'+k+r'\n(.*?)^ *\x60{3}',t,re.S|re.M)); f=lambda p: p.stdout+'FAILED'*bool(p.returncode); r=lambda *c: f(s.run(c,capture_output=True,text=True)); sys.exit(r(sys.executable,'-c',b('python'))!=b('text') or any(r('bash','-c',c).split()!=re.sub('(?m)^# ','',o).split() for c,o in re.findall(r'(?m)^(\w.*)\n((?:# .*\n)+)',b('bash'))))" docs/api.md
see: advanced.md
-->

All public functions are on one class.

## Example

```python
from brill_postaggers import BrillPostagger

tagger = BrillPostagger.from_pretrained("pt")
print(tagger.tag("o gato dorme."))
```

```text
[('o', 'DET'), ('gato', 'NOUN'), ('dorme', 'ADJ'), ('.', 'PUNCT')]
```

The model is statistical and makes mistakes: here `dorme` is a verb, and the model says `ADJ`.

## `BrillPostagger`

| Member | Effect |
| :--- | :--- |
| `MODELS` | a dictionary from language code to the model file name without `.pkl` |
| `from_pretrained(lang)` | static method. Loads the packaged model for `lang.split("-")[0].lower()`. |
| `BrillPostagger(model)` | loads a pickled tagger from the path `model` |
| `tag(sentence)` | tags a string, after `nltk.word_tokenize`, or a list of words |
| `tagger` | the NLTK tagger object inside |

A pickle can run code when it loads. Load only model files that you trust. Construction makes no network call.

## Errors

| Condition | Raised |
| :--- | :--- |
| Unknown code in `from_pretrained` | `KeyError` |
| Wrong path in `BrillPostagger(model)` | `FileNotFoundError` |
| A string without the `punkt_tab` tables | `LookupError`, which names the download command |

The tags are [Universal Dependencies POS tags](https://universaldependencies.org/u/pos/), not Penn Treebank tags. The set is `ADJ`, `ADP`, `ADV`, `AUX`, `CCONJ`, `DET`, `INTJ`, `NOUN`, `NUM`, `PART`, `PRON`, `PROPN`, `PUNCT`, `SCONJ`, `SYM`, `VERB` and `X`.

---
[← Quickstart](quickstart.md) · [Home](index.md) · [Recipes →](advanced.md)
