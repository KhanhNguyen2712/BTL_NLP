from __future__ import annotations

import importlib


def _nltk():
    try:
        return importlib.import_module("nltk")
    except ModuleNotFoundError as exc:
        raise RuntimeError("English backend requires `nltk` to be installed.") from exc


def check_runtime() -> None:
    nltk = _nltk()
    required_paths = (
        ("punkt", "tokenizers/punkt"),
        ("punkt_tab", "tokenizers/punkt_tab/english"),
        ("averaged_perceptron_tagger_eng", "taggers/averaged_perceptron_tagger_eng"),
    )
    missing: list[str] = []
    for package_name, path in required_paths:
        try:
            nltk.data.find(path)
        except LookupError:
            missing.append(package_name)
    if missing:
        raise RuntimeError(
            "Missing NLTK resources for English backend: "
            + ", ".join(missing)
            + ". Install them with nltk.download(...)."
        )


def sent_tokenize(text: str) -> list[str]:
    return list(_nltk().sent_tokenize(text, language="english"))


def word_tokenize(text: str) -> list[str]:
    return list(_nltk().word_tokenize(text, language="english"))


def pos_tag(tokens: list[str]) -> list[tuple[str, str]]:
    return list(_nltk().pos_tag(tokens, lang="eng"))
