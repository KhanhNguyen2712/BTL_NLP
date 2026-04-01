from __future__ import annotations

import importlib


def _underthesea():
    try:
        return importlib.import_module("underthesea")
    except ModuleNotFoundError as exc:
        raise RuntimeError("Vietnamese backend requires `underthesea` to be installed.") from exc


def sent_tokenize(text: str) -> list[str]:
    underthesea = _underthesea()
    if hasattr(underthesea, "sent_tokenize"):
        return list(underthesea.sent_tokenize(text))
    return [text]


def word_tokenize(text: str) -> list[str]:
    return list(_underthesea().word_tokenize(text))


def pos_tag(text: str) -> list[tuple[str, str]]:
    return list(_underthesea().pos_tag(text))


def chunk(text: str) -> list[tuple[str, str, str]]:
    return list(_underthesea().chunk(text))


def dependency_parse(text: str) -> list[tuple[str, int, str]]:
    return list(_underthesea().dependency_parse(text))
