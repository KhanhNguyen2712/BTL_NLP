from __future__ import annotations

import re


LEGAL_NUMBERING_RE = re.compile(r"(?m)\b(\d+(?:\.\d+)+\.)")
MULTISPACE_RE = re.compile(r"[ \t]+")
MULTIBLANK_RE = re.compile(r"\n{3,}")


def normalize_text(text: str) -> str:
    """Normalize raw Vietnamese contract text before clause splitting."""
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = text.replace("“", '"').replace("”", '"')
    text = text.replace("–", "-").replace("—", "-")
    text = text.replace("\ufeff", "")
    text = MULTISPACE_RE.sub(" ", text)
    text = MULTIBLANK_RE.sub("\n\n", text)
    text = "\n".join(line.strip() for line in text.splitlines())
    return text.strip()


def protect_legal_numbering(text: str) -> tuple[str, dict[str, str]]:
    """
    Temporarily protect clause numbering like `1.1.` from sentence splitting.

    TODO:
    - Expand this to cover patterns such as `ĐIỀU 1:`, bullets, and appendix refs.
    - Add protection for abbreviations if your dataset introduces them.
    """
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
    )
    if stripped.startswith(skip_prefixes):
        return True

    # TODO: tinh chỉnh bộ lọc tiêu đề/bullet để không làm mất câu hữu ích.
    return False


def extract_candidate_paragraphs(text: str) -> list[str]:
    paragraphs: list[str] = []
    current: list[str] = []

    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line:
            if current:
                paragraphs.append(" ".join(current).strip())
                current = []
            continue

        if should_skip_line(line):
            if current:
                paragraphs.append(" ".join(current).strip())
                current = []
            continue

        current.append(line)

    if current:
        paragraphs.append(" ".join(current).strip())

    # TODO: cân nhắc giữ lại các bullet như `- Tiền thuê là ...` thành một paragraph riêng.
    return paragraphs
