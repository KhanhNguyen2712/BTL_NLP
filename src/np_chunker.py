from __future__ import annotations

from .tokenizer import chunk as uts_chunk
from .tokenizer import word_tokenize


def clause_to_iob_rows(clause: str) -> list[tuple[str, str]]:
    """
    Convert a clause into token-level IOB rows focused on noun phrases.

    Strategy:
    - Use `underthesea.chunk` to get phrase-level chunk tags.
    - Re-tokenize each phrase using `underthesea.word_tokenize`.
    - Keep only `NP` chunks as `B-NP/I-NP`; map the rest to `O`.

    TODO:
    - Kiểm tra lại cách underthesea gộp multi-word tokens trên dữ liệu hợp đồng.
    - Thêm post-processing cho các span pháp lý như `Bên A`, `Bên B`,
      `Giấy chứng nhận quyền sử dụng đất`.
    - Cân nhắc sửa các trường hợp underthesea gán `B-NP` cho trạng ngữ thời gian
      nhưng bài của bạn không muốn xem đó là danh ngữ mục tiêu.
    """
    chunk_rows = uts_chunk(clause)
    rows: list[tuple[str, str]] = []

    for phrase_text, _pos_tag, chunk_tag in chunk_rows:
        tokens = word_tokenize(phrase_text)

        if chunk_tag.endswith("NP"):
            for index, token in enumerate(tokens):
                label = "B-NP" if index == 0 else "I-NP"
                rows.append((token, label))
        else:
            for token in tokens:
                rows.append((token, "O"))

    return rows


def build_chunks_output(clauses: list[str]) -> list[str]:
    output_lines: list[str] = []

    for clause in clauses:
        for token, label in clause_to_iob_rows(clause):
            output_lines.append(f"{token} {label}")
        output_lines.append("")

    if output_lines and output_lines[-1] == "":
        output_lines.pop()

    return output_lines
