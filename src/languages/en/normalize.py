from __future__ import annotations

import re
import unicodedata


MULTISPACE_RE = re.compile(r"[ \t]+")
MULTIBLANK_RE = re.compile(r"\n{3,}")
BLANK_RE = re.compile(r"(?:\.{3,}|…{2,}|(?:\.\s*){3,}|(?:…\s*){2,})")
ARTICLE_HEADER_RE = re.compile(r"^\s*ARTICLE\s+\d+\b", re.IGNORECASE)
SUBSECTION_RE = re.compile(r"^\s*\d+(?:\.\d+)+\.?")
BULLET_RE = re.compile(r"^\s*[-*]\s+")
LIST_ITEM_RE = re.compile(r"^\s*(?:\([a-zivx]+\)|[a-z]\.|[ivx]+\.)\s+", re.IGNORECASE)
FORM_LABEL_RE = re.compile(
    r"^(?:[-*]\s+)?(?:start date|end date|construction area|usable floor area|structure|grant|number of floors|parcel number|map number|area|form of use|purpose of use|expiry date|the origin of use|beneficiary|account number|at bank)\s*:",
    re.IGNORECASE,
)
CONTENT_HINT_RE = re.compile(
    r"\b(?:party|parties|contract|property|asset|rent|deposit|notice|rights?|obligations?|shall|must|may|agrees?|pays?|returns?|delivers?|leases?|rent|renewal|termination|damages?)\b",
    re.IGNORECASE,
)
REFERENCE_RE = re.compile(
    r"\b((?:Clause|Section|Article)\s+(?:\d+(?:\.\d+)*|[IVXLCDM]+))\b",
    re.IGNORECASE,
)
ABBREVIATION_RE = re.compile(r"\b((?:U\.S|U\.K|Inc|Ltd|Co|No|e\.g|i\.e)\.)", re.IGNORECASE)


def normalize_text(text: str) -> str:
    text = unicodedata.normalize("NFC", text)
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = text.replace("“", '"').replace("”", '"').replace("’", "'")
    text = text.replace("–", "-").replace("—", "-")
    text = text.replace("\ufeff", "")
    text = BLANK_RE.sub(" <BLANK> ", text)
    text = MULTISPACE_RE.sub(" ", text)
    text = MULTIBLANK_RE.sub("\n\n", text)
    text = "\n".join(line.strip() for line in text.splitlines())
    return text.strip()


def _protect_pattern(text: str, pattern: re.Pattern[str], prefix: str) -> tuple[str, dict[str, str]]:
    replacements: dict[str, str] = {}

    def replace(match: re.Match[str]) -> str:
        original = match.group(1)
        placeholder = f"__{prefix}_{len(replacements)}__"
        replacements[placeholder] = original
        return placeholder

    return pattern.sub(replace, text), replacements


def protect_legal_numbering(text: str) -> tuple[str, dict[str, str]]:
    protected, replacements = _protect_pattern(text, REFERENCE_RE, "LEGAL_REF")
    protected, abbreviations = _protect_pattern(protected, ABBREVIATION_RE, "ABBR")
    replacements.update(abbreviations)
    return protected, replacements


def restore_legal_numbering(text: str, replacements: dict[str, str]) -> str:
    for placeholder, original in replacements.items():
        text = text.replace(placeholder, original)
    return text


def trim_before_article_one(text: str) -> str:
    lines = text.splitlines()

    for index, raw_line in enumerate(lines):
        if ARTICLE_HEADER_RE.match(raw_line.strip()):
            return "\n".join(lines[index:]).strip()

    for index, raw_line in enumerate(lines):
        if SUBSECTION_RE.match(raw_line.strip()):
            return "\n".join(lines[index:]).strip()

    return text.strip()


def should_skip_line(line: str) -> bool:
    stripped = line.strip()
    if not stripped:
        return True

    skip_prefixes = (
        "SOCIALIST REPUBLIC OF VIETNAM",
        "Independence - Freedom",
        "HOUSE LEASE CONTRACT",
        "THE LESSOR",
        "THE LESSEE",
        "ARTICLE ",
        "REPRESENTATIVES OF PARTY A",
        "REPRESENTATIVES OF PARTY B",
        "(Signature and seal)",
    )
    return stripped.startswith(skip_prefixes)


def is_section_header(line: str) -> bool:
    stripped = line.strip()
    return bool(ARTICLE_HEADER_RE.match(stripped) or SUBSECTION_RE.match(stripped))


def is_bullet_line(line: str) -> bool:
    stripped = line.strip()
    return bool(BULLET_RE.match(stripped) or LIST_ITEM_RE.match(stripped))


def strip_legal_prefix(line: str) -> str:
    stripped = line.strip()
    stripped = re.sub(r"^\d+(?:\.\d+)+\.?\s*", "", stripped)
    stripped = re.sub(r"^(?:\([a-zivx]+\)|[a-z]\.|[ivx]+\.)\s+", "", stripped, flags=re.IGNORECASE)
    stripped = re.sub(r"^[-*]\s+", "", stripped)
    return stripped.strip()


def is_contentful_subsection(line: str) -> bool:
    core = strip_legal_prefix(line)
    if not core:
        return False
    if ":" in core:
        return bool(CONTENT_HINT_RE.search(core))
    return bool(re.search(r"\b(?:is|are|shall|must|may|agrees?|pays?|returns?|delivers?|leases?|rent|terminates?|renews?)\b", core, re.IGNORECASE))


def is_form_like_line(line: str) -> bool:
    core = strip_legal_prefix(line)
    if not core:
        return True
    if core in {".", ":", ";"}:
        return True
    if FORM_LABEL_RE.match(line.strip()) or FORM_LABEL_RE.match(core):
        return True
    if ":" not in core and not CONTENT_HINT_RE.search(core) and len(core.split()) <= 4:
        return True
    return False


def extract_candidate_paragraphs(text: str) -> list[str]:
    text = trim_before_article_one(text)
    paragraphs: list[str] = []
    current: list[str] = []

    def flush_current() -> None:
        nonlocal current
        if current:
            paragraphs.append(" ".join(current).strip())
            current = []

    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line:
            flush_current()
            continue

        if should_skip_line(line):
            flush_current()
            continue

        if is_section_header(line):
            flush_current()
            if SUBSECTION_RE.match(line) and is_contentful_subsection(line):
                paragraphs.append(line)
            continue

        if is_bullet_line(line):
            flush_current()
            if not is_form_like_line(line):
                paragraphs.append(strip_legal_prefix(line))
            continue

        if is_form_like_line(line):
            flush_current()
            continue

        current.append(line)

    flush_current()
    return paragraphs
