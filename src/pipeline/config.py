from __future__ import annotations

from importlib import import_module
from pathlib import Path
from typing import Callable

from .types import LanguageBackend


DEFAULT_LANGS = ("vi", "en")
DEFAULT_OUTPUT_DIR = Path("output")
DEFAULT_INPUTS = {
    "vi": Path("input/raw_contracts_vi.txt"),
    "en": Path("input/raw_contracts_en.txt"),
}


def _build_vi_backend() -> LanguageBackend:
    return import_module("src.languages.vi").build_backend()


def _build_en_backend() -> LanguageBackend:
    return import_module("src.languages.en").build_backend()


BACKEND_FACTORIES: dict[str, Callable[[], LanguageBackend]] = {
    "vi": _build_vi_backend,
    "en": _build_en_backend,
}


def parse_langs(raw_langs: str) -> list[str]:
    langs = [item.strip().lower() for item in raw_langs.split(",") if item.strip()]
    invalid = [lang for lang in langs if lang not in BACKEND_FACTORIES]
    if invalid:
        supported = ", ".join(sorted(BACKEND_FACTORIES))
        raise ValueError(f"Unsupported language(s): {', '.join(invalid)}. Supported: {supported}")
    return langs or list(DEFAULT_LANGS)


def get_backend(lang: str) -> LanguageBackend:
    return BACKEND_FACTORIES[lang]()
