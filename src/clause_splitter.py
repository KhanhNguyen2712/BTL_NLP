from __future__ import annotations

import re
import unicodedata
from typing import Iterable

from .normalize import protect_legal_numbering, restore_legal_numbering


SENTENCE_SPLIT_RE = re.compile(r'(?<=[.!?])\s+(?=(?:[A-ZÀ-ỴĐ(\"\']))')
SUBSECTION_ONLY_RE = re.compile(r"^\d+(?:\.\d+)*\.?$")
SECTION_PREFIX_RE = re.compile(r"^\d+(?:\.\d+)+\.\s*")
FORMY_FRAGMENT_RE = re.compile(
    r"^(?:đồng|tháng|năm|ngày|người thụ hưởng|tài khoản số|tại ngân hàng|nhà ở|đất ở)[\W\d…./]*$",
    re.IGNORECASE,
)
LABEL_FRAGMENT_RE = re.compile(r"^(?:[-*]\s+)?[\wÀ-ỹ(). ]+\s*:\s*[.…]*$", re.IGNORECASE)
LEAD_IN_RE = re.compile(
    r"^(?:thông tin cụ thể .*?như sau|.*?với thông tin như sau)\s*:?\.*$",
    re.IGNORECASE,
)
SUBJECT_HINT_RE = re.compile(
    r"^(?:bên\s+[a-z0-9]|một bên|bên cho thuê|bên thuê|các bên|hai bên|ông|bà|người|thông báo|việc|trường hợp|nếu|khi|tất cả|các|hợp đồng|nghĩa vụ|thông tin|bất kỳ)\b",
    re.IGNORECASE,
)
FINITE_VERB_RE = re.compile(
    r"\b(?:là|được|phải|sẽ|chịu|có quyền|thanh toán|giao|trả|ký|thuê|gia hạn|chấm dứt|bảo đảm|hỗ trợ|thông báo|cam kết|thỏa thuận|bồi thường|lập|gửi|nhận|mang đi|sử dụng)\b",
    re.IGNORECASE,
)
ENUMERATOR_RE = re.compile(r"^(?:\(?[ivx]+\)|[a-z]\.)\s*", re.IGNORECASE)
LEADING_CONNECTOR_RE = re.compile(r"^(?:và|hoặc)\s+", re.IGNORECASE)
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


def normalize_fragment(fragment: str) -> str:
    fragment = unicodedata.normalize("NFC", fragment)
    fragment = re.sub(r"\s+", " ", fragment).strip(" .;,:-")
    fragment = re.sub(r"^[-*]\s+", "", fragment)
    return fragment.strip()


def strip_section_prefix(fragment: str) -> str:
    return SECTION_PREFIX_RE.sub("", fragment, count=1).strip()


def is_lead_in_clause(fragment: str) -> bool:
    lowered = normalize_fragment(fragment).lower()
    if not lowered:
        return False
    return bool(LEAD_IN_RE.fullmatch(lowered))


def has_finite_verb(fragment: str) -> bool:
    return bool(FINITE_VERB_RE.search(fragment))


def has_independent_subject(fragment: str) -> bool:
    lowered = normalize_fragment(fragment).lower()
    if not lowered:
        return False
    return bool(SUBJECT_HINT_RE.match(lowered))


def can_stand_as_clause(fragment: str) -> bool:
    lowered = normalize_fragment(fragment).lower()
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
    if is_lead_in_clause(lowered):
        return False
    return has_finite_verb(lowered) or "bên " in lowered


def is_clause_like(fragment: str) -> bool:
    lowered = normalize_fragment(fragment).lower()
    if not can_stand_as_clause(lowered):
        return False
    return has_independent_subject(lowered) or lowered.startswith(CLAUSE_HINTS) or "bên " in lowered


def should_split_coordination(left: str, right: str) -> bool:
    left_norm = normalize_fragment(left)
    right_norm = normalize_fragment(right)
    if not left_norm or not right_norm:
        return False
    if not can_stand_as_clause(left_norm):
        return False
    if not can_stand_as_clause(right_norm):
        return False
    if not has_independent_subject(right_norm) and not right_norm.lower().startswith(CLAUSE_HINTS):
        return False
    return True


def split_then_results(fragment: str) -> list[str]:
    if re.search(r"\bthì\b", fragment, re.IGNORECASE) is None:
        return [fragment]

    condition_part, result_part = re.split(r"\bthì\b", fragment, maxsplit=1, flags=re.IGNORECASE)
    condition = normalize_fragment(condition_part)
    result = normalize_fragment(result_part)
    result_parts = [part.strip(" ,;") for part in re.split(r"\s+và\s+", result, flags=re.IGNORECASE) if part.strip(" ,;")]

    if len(result_parts) < 2:
        return [fragment]

    rebuilt: list[str] = []
    first_result = result_parts[0]
    rebuilt.append(f"{condition} thì {first_result}".strip())

    for result_piece in result_parts[1:]:
        if has_independent_subject(result_piece) or result_piece.lower().startswith(CLAUSE_HINTS):
            rebuilt.append(f"Trong trường hợp đó, {result_piece}".strip())
        else:
            rebuilt[-1] = f"{rebuilt[-1]} và {result_piece}".strip()

    return rebuilt


def split_repeated_obligations(fragment: str) -> list[str]:
    match = re.match(r"^(.*?\bphải\b)\s+(.*?)\s+và\s+phải\s+(.*)$", fragment, flags=re.IGNORECASE)
    if not match:
        return [fragment]

    prefix = normalize_fragment(match.group(1))
    first_action = normalize_fragment(match.group(2))
    second_action = normalize_fragment(match.group(3))
    if not prefix or not first_action or not second_action:
        return [fragment]

    return [
        f"{prefix} {first_action}".strip(),
        f"{prefix} {second_action}".strip(),
    ]


def infer_subject_prefix(fragment: str) -> str:
    normalized = normalize_fragment(fragment)
    match = FINITE_VERB_RE.search(normalized)
    if not match:
        return ""
    return normalized[: match.start()].strip(" ,;:")


def clean_enumerated_item(item: str) -> str:
    item = normalize_fragment(item)
    for _ in range(3):
        updated = ENUMERATOR_RE.sub("", item)
        updated = LEADING_CONNECTOR_RE.sub("", updated)
        updated = normalize_fragment(updated)
        if updated == item:
            break
        item = updated
    return normalize_fragment(item)


def split_semicolon_enumeration(fragment: str) -> list[str]:
    if ":" not in fragment or ";" not in fragment:
        return [fragment]

    prefix, remainder = fragment.split(":", 1)
    prefix = normalize_fragment(prefix)
    items = [clean_enumerated_item(part) for part in remainder.split(";") if clean_enumerated_item(part)]

    if len(items) < 2:
        return [fragment]

    subject_prefix = infer_subject_prefix(items[0])
    if subject_prefix and any(not has_independent_subject(item) for item in items[1:]):
        clauses: list[str] = [items[0]]
        for item in items[1:]:
            if has_independent_subject(item):
                clauses.append(item)
            else:
                clauses.append(f"{subject_prefix} {item}".strip())
        return clauses

    return [f"{prefix}: {item}".strip() for item in items]


def expand_special_cases(fragment: str) -> list[str]:
    expanded: list[str] = [fragment]

    for splitter in (split_then_results, split_repeated_obligations, split_semicolon_enumeration):
        next_items: list[str] = []
        for item in expanded:
            next_items.extend(splitter(item))
        expanded = next_items

    return expanded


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

        rebuilt: list[str] = [parts[0]]
        for part in parts[1:]:
            previous = rebuilt[-1]
            if should_split_coordination(previous, part):
                rebuilt.append(part)
            else:
                rebuilt[-1] = f"{previous}, và {part}".strip()
        final_fragments.extend(rebuilt)

    expanded_fragments: list[str] = []
    for fragment in final_fragments:
        expanded_fragments.extend(expand_special_cases(fragment))

    return [frag for frag in expanded_fragments if can_stand_as_clause(frag)]


def postprocess_clause(clause: str) -> str:
    clause = normalize_fragment(clause)
    clause = strip_section_prefix(clause)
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
