# Quickstart

<!-- agent-hint
covers: how to install, load a model and tag a sentence
source: brill_postaggers/__init__.py
generated: no
verify: python -c "from brill_postaggers import BrillPostagger as B; assert sorted(B.MODELS) == ['ca','da','de','en','es','eu','fr','gl','it','nl','pt'] and B.from_pretrained('PT-BR').tag(['bom','dia']) == [('bom','ADJ'),('dia','NOUN')]"
see: api.md
-->

This page takes you from install to a tagged sentence.

## Example

```python
from brill_postaggers import BrillPostagger

tagger = BrillPostagger.from_pretrained("en")
for word, tag in tagger.tag("the quick brown fox jumps over the lazy dog"):
    print(f"{word:<8} {tag}")
```

```text
the      DET
quick    ADJ
brown    NOUN
fox      NOUN
jumps    VERB
over     ADV
the      DET
lazy     ADJ
dog      NOUN
```

## Steps

1. Install the package. The PyPI name is singular, the import name is plural.

   ```bash
   uv pip install --prerelease=allow brill_postagger
   ```

2. Get the tokenizer tables once. NLTK keeps them under `~/nltk_data`.

   ```bash
   python -m nltk.downloader punkt_tab
   ```

3. Load a model with `from_pretrained` and the language code.
4. Call `tag` with a string. It splits the string into words with NLTK and returns `(word, tag)` tuples, punctuation included. With a list of words, `tag` does not split, and it needs no download.

## Language codes

The codes are the keys of `BrillPostagger.MODELS`:

```python
from brill_postaggers import BrillPostagger

print(sorted(BrillPostagger.MODELS))
```

```text
['ca', 'da', 'de', 'en', 'es', 'eu', 'fr', 'gl', 'it', 'nl', 'pt']
```

`from_pretrained` puts the code in lower case and cuts a region after a hyphen, so `PT-BR` gives the Portuguese model. An underscore (`pt_PT`) is not cut and raises `KeyError`.

---
[Home](index.md) · [API →](api.md)
