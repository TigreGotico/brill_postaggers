# brill_postaggers documentation

<!-- agent-hint
covers: the reading order of the docs and one line for each page
source: docs/
generated: no
verify: python -c "import re,sys,subprocess as s,textwrap as w; t=open(sys.argv[1]).read(); b=lambda k: ''.join(w.dedent(x) for x in re.findall(r'^ *\x60{3}'+k+r'\n(.*?)^ *\x60{3}',t,re.S|re.M)); f=lambda p: p.stdout+'FAILED'*bool(p.returncode); r=lambda *c: f(s.run(c,capture_output=True,text=True)); sys.exit(r(sys.executable,'-c',b('python'))!=b('text') or any(r('bash','-c',c).split()!=re.sub('(?m)^# ','',o).split() for c,o in re.findall(r'(?m)^(\w.*)\n((?:# .*\n)+)',b('bash'))))" docs/index.md && diff <(ls docs/*.md | grep -v index.md | xargs -n1 basename | sort) <(grep -o '([a-z0-9-]*\.md)' docs/index.md | tr -d '()' | sort -u)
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
