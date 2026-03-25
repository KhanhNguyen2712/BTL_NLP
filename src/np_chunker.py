from __future__ import annotations

from .tokenizer import chunk as uts_chunk

NOMINAL_VP_CONTINUATION_PAIRS = {
    ("tiền", "thuê"),
    ("hợp_đồng", "thuê"),
    ("thời_hạn", "thuê"),
    ("tài_sản", "thuê"),
    ("quyền", "sử_dụng"),
    ("đề_nghị", "gia_hạn"),
}


def split_chunk_text(text: str) -> list[str]:
    """
    Split phrase-level chunk text into visible word-level tokens.

    underthesea may return multi-word words joined by `_` such as `toan_bo`.
    The assignment output expects visible words, so `_` is expanded again.
    """
    tokens: list[str] = []

    for part in text.split():
        pieces = [piece for piece in part.split("_") if piece]
        if pieces:
            tokens.extend(pieces)

    return tokens


def normalize_phrase_key(text: str) -> str:
    return "_".join(split_chunk_text(text)).lower()


def should_extend_np_with_non_np(
    previous_phrase_key: str | None,
    current_phrase_key: str,
    chunk_tag: str,
) -> bool:
    if not chunk_tag.endswith("VP"):
        return False
    if previous_phrase_key is None:
        return False
    return (previous_phrase_key, current_phrase_key) in NOMINAL_VP_CONTINUATION_PAIRS


def chunk_rows_to_iob_rows(chunk_rows: list[tuple[str, str, str]]) -> list[tuple[str, str]]:
    """
    Convert phrase-level chunk rows into token-level IOB rows.

    Rules:
    - Only NP chunks remain as `B-NP/I-NP`.
    - Consecutive NP chunks are merged into one continuous NP span.
    - All non-NP chunks are mapped to `O`.
    """
    rows: list[tuple[str, str]] = []
    in_np_span = False
    previous_np_phrase_key: str | None = None

    for phrase_text, _pos_tag, chunk_tag in chunk_rows:
        tokens = split_chunk_text(phrase_text)
        if not tokens:
            continue

        phrase_key = normalize_phrase_key(phrase_text)

        if chunk_tag.endswith("NP"):
            for index, token in enumerate(tokens):
                label = "B-NP" if index == 0 and not in_np_span else "I-NP"
                rows.append((token, label))
            in_np_span = True
            previous_np_phrase_key = phrase_key
        elif in_np_span and should_extend_np_with_non_np(previous_np_phrase_key, phrase_key, chunk_tag):
            for token in tokens:
                rows.append((token, "I-NP"))
            previous_np_phrase_key = phrase_key
        else:
            for token in tokens:
                rows.append((token, "O"))
            in_np_span = False
            previous_np_phrase_key = None

    return rows


def clause_to_iob_rows(clause: str) -> list[tuple[str, str]]:
    chunk_rows = uts_chunk(clause)
    return chunk_rows_to_iob_rows(chunk_rows)


def build_chunks_output(clauses: list[str]) -> list[str]:
    output_lines: list[str] = []

    for clause in clauses:
        for token, label in clause_to_iob_rows(clause):
            output_lines.append(f"{token} {label}")
        output_lines.append("")

    if output_lines and output_lines[-1] == "":
        output_lines.pop()

    return output_lines
