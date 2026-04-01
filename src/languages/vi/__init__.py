from __future__ import annotations

from pathlib import Path

from ...pipeline.types import LanguageBackend
from .chunker import build_chunks_output
from .clause_splitter import split_into_clauses
from .dependency import parse_clauses
from .normalize import extract_candidate_paragraphs
from .normalize import normalize_text


def build_backend() -> LanguageBackend:
    return LanguageBackend(
        code="vi",
        default_input=Path("input/raw_contracts_vi.txt"),
        normalize_text=normalize_text,
        extract_candidate_paragraphs=extract_candidate_paragraphs,
        split_into_clauses=split_into_clauses,
        build_chunks_output=build_chunks_output,
        parse_clauses=parse_clauses,
        check_runtime=None,
    )
