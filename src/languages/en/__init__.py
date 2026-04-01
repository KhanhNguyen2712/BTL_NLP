from __future__ import annotations

from pathlib import Path

from ...pipeline.types import LanguageBackend
from .chunker import build_chunks_output
from .clause_splitter import split_into_clauses
from .dependency import check_runtime as check_dependency_runtime
from .dependency import parse_clauses
from .normalize import extract_candidate_paragraphs
from .normalize import normalize_text
from .tokenizer import check_runtime as check_tokenizer_runtime


def check_runtime() -> None:
    check_tokenizer_runtime()
    check_dependency_runtime()


def build_backend() -> LanguageBackend:
    return LanguageBackend(
        code="en",
        default_input=Path("input/raw_contracts_en.txt"),
        normalize_text=normalize_text,
        extract_candidate_paragraphs=extract_candidate_paragraphs,
        split_into_clauses=split_into_clauses,
        build_chunks_output=build_chunks_output,
        parse_clauses=parse_clauses,
        check_runtime=check_runtime,
    )
