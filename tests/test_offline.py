import nltk
import pytest

from brill_postaggers import BrillPostagger


def no_network(*a, **k):
    raise AssertionError("network call")


def test_constructor_makes_no_download(monkeypatch):
    monkeypatch.setattr(nltk, "download", no_network)
    tagger = BrillPostagger.from_pretrained("pt")
    assert [w for w, _ in tagger.tag(["o", "gato", "correu"])] == ["o", "gato", "correu"]


def test_string_without_punkt_names_download_command(monkeypatch):
    def missing(path):
        raise LookupError(path)

    monkeypatch.setattr(nltk.data, "find", missing)
    tagger = BrillPostagger.from_pretrained("pt")
    with pytest.raises(LookupError, match="nltk.downloader punkt_tab"):
        tagger.tag("O gato correu.")
