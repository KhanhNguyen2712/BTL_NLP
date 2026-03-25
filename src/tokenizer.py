from __future__ import annotations

import underthesea

def sent_tokenize(text: str) -> list[str]:
    if hasattr(underthesea, "sent_tokenize"):
        return list(underthesea.sent_tokenize(text))
    return [text]


def word_tokenize(text: str) -> list[str]:
    tokens = underthesea.word_tokenize(text)
    return list(tokens)


def pos_tag(text: str) -> list[tuple[str, str]]:
    return list(underthesea.pos_tag(text))


def chunk(text: str) -> list[tuple[str, str, str]]:
    return list(underthesea.chunk(text))


def dependency_parse(text: str) -> list[tuple[str, int, str]]:
    return list(underthesea.dependency_parse(text))
