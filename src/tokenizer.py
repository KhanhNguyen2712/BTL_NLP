from __future__ import annotations

from typing import Any


class UndertheseaUnavailableError(RuntimeError):
    pass


def _import_underthesea() -> Any:
    try:
        import underthesea  # type: ignore
    except ModuleNotFoundError as exc:
        raise UndertheseaUnavailableError(
            "Không tìm thấy `underthesea`. Hãy cài bằng `pip install underthesea` "
            "hoặc `pip install 'underthesea[deep]'` nếu cần dependency parsing."
        ) from exc
    return underthesea


def sent_tokenize(text: str) -> list[str]:
    underthesea = _import_underthesea()
    if hasattr(underthesea, "sent_tokenize"):
        return list(underthesea.sent_tokenize(text))
    return [text]


def word_tokenize(text: str) -> list[str]:
    underthesea = _import_underthesea()
    tokens = underthesea.word_tokenize(text)
    return list(tokens)


def pos_tag(text: str) -> list[tuple[str, str]]:
    underthesea = _import_underthesea()
    return list(underthesea.pos_tag(text))


def chunk(text: str) -> list[tuple[str, str, str]]:
    underthesea = _import_underthesea()
    return list(underthesea.chunk(text))


def dependency_parse(text: str) -> list[tuple[str, int, str]]:
    underthesea = _import_underthesea()

    if not hasattr(underthesea, "dependency_parse"):
        raise UndertheseaUnavailableError(
            "`underthesea.dependency_parse` không khả dụng. "
            "Thử cài `pip install 'underthesea[deep]'`."
        )

    return list(underthesea.dependency_parse(text))
