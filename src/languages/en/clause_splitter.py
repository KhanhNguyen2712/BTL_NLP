from __future__ import annotations

import re
from typing import Iterable

from .normalize import protect_legal_numbering
from .normalize import restore_legal_numbering
from .tokenizer import sent_tokenize


SECTION_PREFIX_RE = re.compile(r"^\d+(?:\.\d+)+\.?\s*")
SUBSECTION_ONLY_RE = re.compile(r"^\d+(?:\.\d+)*\.?$")
LABEL_FRAGMENT_RE = re.compile(r"^[\w() .'-]+\s*:\s*$", re.IGNORECASE)
LEAD_IN_RE = re.compile(r"^(?:the specific information .*? as follows|.*? with the following information)\s*:?\.*$", re.IGNORECASE)
SUBJECT_HINT_RE = re.compile(
    r"^(?:party\s+[ab]|lessor|lessee|buyer|seller|both parties|the parties|the company|the tenant|the landlord|either party|each party|this contract|the property|the leased asset)\b",
    re.IGNORECASE,
)
FINITE_VERB_RE = re.compile(
    r"\b(?:is|are|shall|must|may|agrees?|pays?|returns?|delivers?|leases?|rents?|renews?|terminates?|notifies?|responds?|refunds?)\b",
    re.IGNORECASE,
)
ENUMERATOR_RE = re.compile(r"^(?:\(?[a-zivx]+\)|[a-z]\.)\s*", re.IGNORECASE)
LEADING_CONNECTOR_RE = re.compile(r"^(?:and|or)\s+", re.IGNORECASE)
CLAUSE_HINTS = (
    "if",
    "when",
    "unless",
    "provided that",
    "subject to",
    "in the event that",
)


def split_sentences(text: str) -> list[str]:
    protected, replacements = protect_legal_numbering(text)
    chunks = [part.strip() for part in sent_tokenize(protected) if part.strip()]
    return [restore_legal_numbering(item, replacements) for item in chunks]


def normalize_fragment(fragment: str) -> str:
    fragment = re.sub(r"\s+", " ", fragment).strip(" .;,:-")
    fragment = re.sub(r"^[-*]\s+", "", fragment)
    return fragment.strip()


def strip_section_prefix(fragment: str) -> str:
    return SECTION_PREFIX_RE.sub("", fragment, count=1).strip()


def is_lead_in_clause(fragment: str) -> bool:
    lowered = normalize_fragment(fragment).lower()
    return bool(lowered) and bool(LEAD_IN_RE.fullmatch(lowered))


def has_finite_verb(fragment: str) -> bool:
    return bool(FINITE_VERB_RE.search(fragment))


def has_independent_subject(fragment: str) -> bool:
    lowered = normalize_fragment(fragment).lower()
    return bool(lowered) and bool(SUBJECT_HINT_RE.match(lowered))


def can_stand_as_clause(fragment: str) -> bool:
    lowered = normalize_fragment(fragment).lower()
    if not lowered or len(lowered) < 6:
        return False
    if SUBSECTION_ONLY_RE.fullmatch(lowered) or LABEL_FRAGMENT_RE.fullmatch(lowered):
        return False
    if is_lead_in_clause(lowered):
        return False
    return has_finite_verb(lowered) or "party " in lowered


def is_clause_like(fragment: str) -> bool:
    lowered = normalize_fragment(fragment).lower()
    if not can_stand_as_clause(lowered):
        return False
    return has_independent_subject(lowered) or lowered.startswith(CLAUSE_HINTS) or "party " in lowered


def should_split_coordination(left: str, right: str) -> bool:
    left_norm = normalize_fragment(left)
    right_norm = normalize_fragment(right)
    if not left_norm or not right_norm:
        return False
    if not can_stand_as_clause(left_norm) or not can_stand_as_clause(right_norm):
        return False
    if not has_independent_subject(right_norm) and not right_norm.lower().startswith(CLAUSE_HINTS):
        return False
    return True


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
    return [f"{prefix}: {item}".strip() for item in items]


def _split_on_markers(sentence: str) -> list[str]:
    fragments = [sentence.strip()]

    for marker in CLAUSE_HINTS:
        next_fragments: list[str] = []
        for fragment in fragments:
            pattern = re.compile(rf"(?i)(?=\b{re.escape(marker)}\b)")
            parts = [part.strip(" ,;") for part in pattern.split(fragment) if part.strip(" ,;")]
            next_fragments.extend(parts or [fragment])
        fragments = next_fragments

    final_fragments: list[str] = []
    for fragment in fragments:
        parts = [part.strip(" ,;") for part in re.split(r"\s*,\s+and\s+", fragment, flags=re.IGNORECASE) if part.strip(" ,;")]
        if len(parts) == 1:
            final_fragments.append(fragment.strip())
            continue
        rebuilt: list[str] = [parts[0]]
        for part in parts[1:]:
            previous = rebuilt[-1]
            if should_split_coordination(previous, part):
                rebuilt.append(part)
            else:
                rebuilt[-1] = f"{previous}, and {part}".strip()
        final_fragments.extend(rebuilt)

    expanded_fragments: list[str] = []
    for fragment in final_fragments:
        expanded_fragments.extend(split_semicolon_enumeration(fragment))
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
            candidates = _split_on_markers(sentence) or [sentence]
            for candidate in candidates:
                clause = postprocess_clause(candidate)
                if clause and is_clause_like(clause):
                    clauses.append(clause)
    return clauses
