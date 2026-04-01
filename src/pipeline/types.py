from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Callable
from typing import Iterable


NormalizeTextFn = Callable[[str], str]
ExtractParagraphsFn = Callable[[str], list[str]]
SplitClausesFn = Callable[[Iterable[str]], list[str]]
BuildChunksFn = Callable[[list[str]], list[str]]
ParseClausesFn = Callable[[list[str]], list[dict]]
RuntimeCheckFn = Callable[[], None]


@dataclass(frozen=True)
class LanguageBackend:
    code: str
    default_input: Path
    normalize_text: NormalizeTextFn
    extract_candidate_paragraphs: ExtractParagraphsFn
    split_into_clauses: SplitClausesFn
    build_chunks_output: BuildChunksFn
    parse_clauses: ParseClausesFn
    check_runtime: RuntimeCheckFn | None = None
