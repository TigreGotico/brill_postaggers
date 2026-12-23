# Languages

<!-- agent-hint
covers: the supported languages, their model files and the licences of their treebanks
source: brill_postaggers/__init__.py, train/train.py
generated: no
verify: python -c "import re; from brill_postaggers import BrillPostagger as B; R=re.findall(r'(?m)^\| (\x60.*?) \| \x60(\S+)\x60 \|',open('docs/languages.md').read()); assert {re.findall(r'\x60(\w\w)\x60',c)[-1]:m for c,m in R}==B.MODELS and len(R)==len(B.MODELS)"
see: training.md
-->

Each language has its own model, trained on one [Universal Dependencies](https://github.com/UniversalDependencies) treebank.

## Treebanks and licences

The licence column is the one that the README of the treebank repository states. Check it before you use a model, in particular for commercial use.

| Code you pass | Model | Treebank | Treebank licence |
| :--- | :--- | :--- | :--- |
| `pt-PT`, `pt-BR`, `pt` | `pt_bosque-ud-brill` | Portuguese Bosque | CC BY-SA 4.0 |
| `es-CO`, `es` | `es_ancora-ud-brill` | Spanish AnCora | CC BY 4.0 |
| `fr` | `fr_gsd-ud-brill` | French GSD | CC BY-SA 4.0 |
| `it` | `it_vit-ud-brill` | Italian VIT | CC BY-NC-SA 3.0 |
| `de` | `de_gsd-ud-brill` | German GSD | CC BY-SA 4.0 |
| `nl` | `nl_alpino-ud-brill` | Dutch Alpino | CC BY-SA 4.0 |
| `da` | `da_ddt-ud-brill` | Danish DDT | CC BY-SA 4.0 |
| none (Kabyle, `kab`) | none | | |
| none (Hindi, `hi-IN`) | none | | |
| none (Bengali, `bn-IN`) | none | | |
| none (Marwari, `mwr`) | none | | |
| `ca` | `ca_ancora-ud-brill` | Catalan AnCora | CC BY 4.0 |
| `en` | `en_ewt-ud-brill` | English EWT | CC BY-SA 4.0 |
| `eu` | `eu_bdt-ud-brill` | Basque BDT | CC BY-NC-SA 3.0 |
| `gl` | `gl_ctg-ud-brill` | Galician CTG | CC BY-NC-SA 3.0 |

A regional code gives the model of the base language. There is no model for one region only.

---
[← Recipes](advanced.md) · [Home](index.md) · [Training →](training.md)
