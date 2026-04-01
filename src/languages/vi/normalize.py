from __future__ import annotations

import re
import unicodedata


LEGAL_NUMBERING_RE = re.compile(r"(?m)\b(\d+(?:\.\d+)+\.)")
MULTISPACE_RE = re.compile(r"[ \t]+")
MULTIBLANK_RE = re.compile(r"\n{3,}")
BLANK_RE = re.compile(r"(?:\.{3,}|…{2,}|(?:\.\s*){3,}|(?:…\s*){2,})")
ARTICLE_HEADER_RE = re.compile(r"^\s*ĐIỀU\s+\d+\b", re.IGNORECASE)
SUBSECTION_RE = re.compile(r"^\s*\d+(?:\.\d+)+\.")
BULLET_RE = re.compile(r"^\s*[-*]\s+")
LIST_SECTION_RE = re.compile(r"^\s*\d+\.\s+")
FORM_LABEL_RE = re.compile(
    r"^(?:[-*]\s+)?(?:ngày bắt đầu|ngày kết thúc|diện tích(?: xây dựng| sử dụng)?|kết cấu|cấp \(hạng\)|số tầng|thửa đất số|tờ bản đồ số|hình thức sử dụng|mục đích sử dụng|thời hạn sử dụng|nguồn gốc sử dụng|người thụ hưởng|tài khoản số|tại ngân hàng)\s*:",
    re.IGNORECASE,
)
CONTENT_HINT_RE = re.compile(
    r"\b(?:bên|các bên|hai bên|hợp đồng|tài sản|tiền thuê|đặt cọc|thông báo|quyền|nghĩa vụ|được|phải|sẽ|chịu|thanh toán|giao|trả|ký|thuê|gia hạn|chấm dứt|bồi thường)\b",
    re.IGNORECASE,
)


def normalize_text(text: str) -> str:
    text = unicodedata.normalize("NFC", text)
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = text.replace("“", '"').replace("”", '"')
    text = text.replace("–", "-").replace("—", "-")
    text = text.replace("\ufeff", "")
    text = BLANK_RE.sub(" <BLANK> ", text)
    text = MULTISPACE_RE.sub(" ", text)
    text = MULTIBLANK_RE.sub("\n\n", text)
    text = "\n".join(line.strip() for line in text.splitlines())
    return text.strip()


def protect_legal_numbering(text: str) -> tuple[str, dict[str, str]]:
    replacements: dict[str, str] = {}

    def replace(match: re.Match[str]) -> str:
        original = match.group(1)
        placeholder = f"__LEGAL_REF_{len(replacements)}__"
        replacements[placeholder] = original
        return placeholder

    protected = LEGAL_NUMBERING_RE.sub(replace, text)
    return protected, replacements


def restore_legal_numbering(text: str, replacements: dict[str, str]) -> str:
    for placeholder, original in replacements.items():
        text = text.replace(placeholder, original)
    return text


def should_skip_line(line: str) -> bool:
    stripped = line.strip()
    if not stripped:
        return True

    skip_prefixes = (
        "CỘNG HÒA",
        "Độc lập",
        "---***---",
        "HỢP ĐỒNG THUÊ NHÀ",
        "ĐIỀU ",
        "ĐẠI DIỆN BÊN",
        "(Ký tên, đóng dấu)",
    )
    return stripped.startswith(skip_prefixes)


def trim_before_article_one(text: str) -> str:
    lines = text.splitlines()

    for index, raw_line in enumerate(lines):
        line = raw_line.strip()
        if ARTICLE_HEADER_RE.match(line):
            return "\n".join(lines[index:]).strip()

    for index, raw_line in enumerate(lines):
        line = raw_line.strip()
        if SUBSECTION_RE.match(line):
            return "\n".join(lines[index:]).strip()

    return text.strip()


def is_section_header(line: str) -> bool:
    stripped = line.strip()
    return bool(ARTICLE_HEADER_RE.match(stripped) or SUBSECTION_RE.match(stripped))


def is_bullet_line(line: str) -> bool:
    return bool(BULLET_RE.match(line.strip()))


def strip_legal_prefix(line: str) -> str:
    stripped = line.strip()
    stripped = re.sub(r"^\d+(?:\.\d+)+\.\s*", "", stripped)
    stripped = re.sub(r"^\d+\.\s*", "", stripped)
    stripped = re.sub(r"^[-*]\s+", "", stripped)
    return stripped.strip()


def is_contentful_subsection(line: str) -> bool:
    stripped = line.strip()
    without_prefix = strip_legal_prefix(stripped)
    if not without_prefix:
        return False
    if not re.search(r"[:;.!?]$", without_prefix):
        return False
    if ":" in without_prefix:
        return bool(CONTENT_HINT_RE.search(without_prefix))
    return bool(re.search(r"\b(?:là|được|phải|sẽ|chịu|thanh toán|giao|trả|ký|thuê|gia hạn|chấm dứt|cam kết|thỏa thuận)\b", without_prefix, re.IGNORECASE))


def is_form_like_line(line: str) -> bool:
    stripped = line.strip()
    core = strip_legal_prefix(stripped)

    if not core:
        return True
    if core in {".", ":", ";"}:
        return True
    if FORM_LABEL_RE.match(stripped) or FORM_LABEL_RE.match(core):
        return True
    if LIST_SECTION_RE.match(stripped) and ":" not in stripped and not CONTENT_HINT_RE.search(core):
        return True
    return core.startswith(". ")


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
                paragraphs.append(line)
            continue

        if is_form_like_line(line):
            flush_current()
            continue

        current.append(line)

    flush_current()
    return paragraphs
