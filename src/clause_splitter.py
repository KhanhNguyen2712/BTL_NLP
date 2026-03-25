from __future__ import annotations

import re
from typing import Iterable

from .normalize import protect_legal_numbering, restore_legal_numbering


SENTENCE_SPLIT_RE = re.compile(r"(?<=[.!?])\s+")
SUBSECTION_ONLY_RE = re.compile(r"^\d+(?:\.\d+)*\.?$")
FORMY_FRAGMENT_RE = re.compile(
    r"^(?:đồng|tháng|năm|ngày|người thụ hưởng|tài khoản số|tại ngân hàng|nhà ở|đất ở)[\W\d…./]*$",
    re.IGNORECASE,
)
LABEL_FRAGMENT_RE = re.compile(r"^(?:[-*]\s+)?[\wÀ-ỹ(). ]+\s*:\s*[.…]*$", re.IGNORECASE)
CLAUSE_HINTS = (
    "nếu",
    "khi",
    "trong trường hợp",
    "với điều kiện",
    "miễn là",
    "đồng thời",
)
VERB_HINTS = (
    "là",
    "được",
    "phải",
    "sẽ",
    "chịu",
    "thanh toán",
    "giao",
    "trả",
    "ký",
    "thuê",
    "gia hạn",
)


def split_sentences(text: str) -> list[str]:
    protected, replacements = protect_legal_numbering(text)
    chunks = [part.strip() for part in SENTENCE_SPLIT_RE.split(protected) if part.strip()]
    return [restore_legal_numbering(item, replacements) for item in chunks]


def is_clause_like(fragment: str) -> bool:
    lowered = fragment.lower().strip(" .;,:-")
    if not lowered:
        return False
    if len(lowered) < 6:
        return False
    if SUBSECTION_ONLY_RE.fullmatch(lowered):
        return False
    if FORMY_FRAGMENT_RE.fullmatch(lowered):
        return False
    if LABEL_FRAGMENT_RE.fullmatch(lowered):
        return False
    if lowered.startswith("."):
        return False
    return any(hint in lowered for hint in VERB_HINTS) or "bên " in lowered


def _split_on_markers(sentence: str) -> list[str]:
    """
    Baseline clause splitting by markers and punctuation.

    TODO:
    - Thay heuristic đơn giản này bằng scoring như trong plan.
    - Kiểm soát tốt hơn trường hợp liệt kê `thuế, phí, lệ phí`.
    - Xử lý riêng `và/hoặc`.
    """
    fragments = [sentence.strip()]

    for marker in CLAUSE_HINTS:
        next_fragments: list[str] = []
        for fragment in fragments:
            pattern = re.compile(rf"(?i)(?=\\b{re.escape(marker)}\\b)")
            parts = [part.strip(" ,;") for part in pattern.split(fragment) if part.strip(" ,;")]
            next_fragments.extend(parts or [fragment])
        fragments = next_fragments

    final_fragments: list[str] = []
    for fragment in fragments:
        parts = [part.strip(" ,;") for part in re.split(r"\s*,\s+và\s+", fragment, flags=re.IGNORECASE) if part.strip(" ,;")]
        if len(parts) == 1:
            final_fragments.append(fragment.strip())
            continue
        for part in parts:
            final_fragments.append(part.strip())

    return [frag for frag in final_fragments if is_clause_like(frag)]


def postprocess_clause(clause: str) -> str:
    clause = re.sub(r"\s+", " ", clause).strip(" ,;")
    clause = re.sub(r"^[-*]\s+", "", clause)
    if clause and clause[-1] not in ".!?":
        clause += "."
    return clause


def split_into_clauses(paragraphs: Iterable[str]) -> list[str]:
    clauses: list[str] = []

    for paragraph in paragraphs:
        for sentence in split_sentences(paragraph):
            candidates = _split_on_markers(sentence)
            if not candidates:
                candidates = [sentence]
            for candidate in candidates:
                clause = postprocess_clause(candidate)
                if clause and is_clause_like(clause):
                    clauses.append(clause)

    return clauses
