# API reference

Everything public lives in one module: `brill_postaggers`.

```python
from brill_postaggers import BrillPostagger
```

## `class BrillPostagger`

A thin wrapper around a pickled NLTK Brill tagger.

### `BrillPostagger.MODELS`

Class attribute. A `dict[str, str]` that maps a language code to the model
file stem shipped in the package:

```python
BrillPostagger.MODELS == {
    "ca": "ca_ancora-ud-brill",
    "da": "da_ddt-ud-brill",
    "de": "de_gsd-ud-brill",
    "en": "en_ewt-ud-brill",
    "es": "es_ancora-ud-brill",
    "eu": "eu_bdt-ud-brill",
    "fr": "fr_gsd-ud-brill",
    "gl": "gl_ctg-ud-brill",
    "it": "it_vit-ud-brill",
    "nl": "nl_alpino-ud-brill",
    "pt": "pt_bosque-ud-brill",
}
```

The stems encode the source treebank. For example, `pt_bosque` is the
Portuguese Bosque UD treebank. Use the keys to list the supported languages:

```python
for code in sorted(BrillPostagger.MODELS):
    print(code)
```

### `BrillPostagger.from_pretrained(lang: str) -> BrillPostagger`

Static method. The normal entry point. It does the following:

1. Normalizes `lang` with `lang.split("-")[0].lower()`, so `"PT-BR"` becomes `"pt"`.
2. Looks the code up in `MODELS`, raising `KeyError` for an unknown code.
3. Loads the bundled `<stem>.pkl` from the package directory.
4. Returns a ready `BrillPostagger`.

```python
tagger = BrillPostagger.from_pretrained("es")
```

The region split only handles a `-` separator. `"pt-BR"` normalizes, but
`"pt_PT"` passes through unchanged and raises `KeyError`. Pass the bare
two-letter code when in doubt.

### `BrillPostagger(model: str)`

Constructor. `model` is the absolute path to a pickled NLTK tagger. Loading
an instance makes no network call. You rarely call this directly (prefer `from_pretrained`), but it
lets you load a model you trained yourself:

```python
tagger = BrillPostagger("/path/to/my_lang-brill.pkl")
```

### `BrillPostagger.tag(sentence: str | list[str]) -> list[tuple[str, str]]`

Instance method. Word-tokenizes a string with `nltk.word_tokenize` (needs the
`punkt_tab` data; raises `LookupError` naming the download command when it is
missing). A list of tokens skips tokenizing and needs no download. Then it runs the Brill tagger over the tokens. Returns a list of `(token, tag)`
tuples in order, with punctuation kept as its own token:

```python
tagger = BrillPostagger.from_pretrained("pt")
tagger.tag("o gato dorme.")
# [('o', 'DET'), ('gato', 'NOUN'), ('dorme', 'VERB'), ('.', 'PUNCT')]
```

Tags are [Universal Dependencies POS tags](https://universaldependencies.org/u/pos/):
`ADJ`, `ADP`, `ADV`, `AUX`, `CCONJ`, `DET`, `INTJ`, `NOUN`, `NUM`, `PART`,
`PRON`, `PROPN`, `PUNCT`, `SCONJ`, `SYM`, `VERB`, `X`.

## Instance attributes

| Attribute | Type | Notes |
| --- | --- | --- |
| `tagger` | NLTK Brill tagger | The unpickled model. It exposes its own `.tag(tokens)` over pre-tokenized lists. |

If you already have tokens, you can bypass `word_tokenize` and call the
wrapped NLTK model directly through the `.tagger` attribute:

```python
tagger = BrillPostagger.from_pretrained("en")
tagger.tagger.tag(["hello", "world"])
# [('hello', 'INTJ'), ('world', 'NOUN')]
```

## Errors

| Condition | Raised |
| --- | --- |
| Unknown language code in `from_pretrained` | `KeyError` |
| Bad path in `BrillPostagger(model)` | `FileNotFoundError` |

---
[← Quickstart](quickstart.md) · [Home](../README.md) · [Advanced →](advanced.md)
