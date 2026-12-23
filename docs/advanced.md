# Recipes

<!-- agent-hint
covers: how to do common tasks with the tagger
source: brill_postaggers/__init__.py, examples/
generated: no
verify: python -c "import re,sys,subprocess as s,textwrap as w; t=open(sys.argv[1]).read(); b=lambda k: ''.join(w.dedent(x) for x in re.findall(r'^ *\x60{3}'+k+r'\n(.*?)^ *\x60{3}',t,re.S|re.M)); f=lambda p: p.stdout+'FAILED'*bool(p.returncode); r=lambda *c: f(s.run(c,capture_output=True,text=True)); sys.exit(r(sys.executable,'-c',b('python'))!=b('text') or any(r('bash','-c',c).split()!=re.sub('(?m)^# ','',o).split() for c,o in re.findall(r'(?m)^(\w.*)\n((?:# .*\n)+)',b('bash'))))" docs/advanced.md
see: languages.md
-->

This page shows common tasks.

## Keep the nouns

```python
from brill_postaggers import BrillPostagger

tagger = BrillPostagger.from_pretrained("pt")
tagged = tagger.tag("o gato preto dorme no sofá")
print([w for w, tag in tagged if tag == "NOUN"])
```

```text
['gato', 'sofá']
```

## Refuse an unknown language

```python
from brill_postaggers import BrillPostagger

def safe_tagger(lang: str):
    code = lang.split("-")[0].lower()
    if code not in BrillPostagger.MODELS:
        return None
    return BrillPostagger.from_pretrained(code)

print(safe_tagger("pt-PT") is not None)
print(safe_tagger("ja"))
```

```text
True
None
```

## Load each language once

Each construction loads a model from disk. Keep one tagger for each language:

```python
from functools import lru_cache
from brill_postaggers import BrillPostagger

@lru_cache(maxsize=None)
def tagger_for(lang: str) -> BrillPostagger:
    return BrillPostagger.from_pretrained(lang)
```

## Use your own words

Pass a list to `tag`, and it does not split the words:

```python
from brill_postaggers import BrillPostagger

tagger = BrillPostagger.from_pretrained("en")
print(tagger.tag(["state", "-", "of", "-", "the", "-", "art"]))
```

```text
[('state', 'NOUN'), ('-', 'PUNCT'), ('of', 'ADP'), ('-', 'PUNCT'), ('the', 'DET'), ('-', 'PUNCT'), ('art', 'NOUN')]
```

## Count the tags

```python
from collections import Counter
from brill_postaggers import BrillPostagger

tagger = BrillPostagger.from_pretrained("es")
text = "el rápido zorro marrón salta sobre el perro perezoso"
print(Counter(tag for _, tag in tagger.tag(text)).most_common(3))
```

```text
[('ADJ', 3), ('NOUN', 3), ('DET', 2)]
```

---
[← API](api.md) · [Home](index.md) · [Languages →](languages.md)
