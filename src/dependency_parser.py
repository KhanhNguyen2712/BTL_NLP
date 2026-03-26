from __future__ import annotations
import os
# Force torch/underthesea to ignore CUDA before they are imported.
os.environ["CUDA_VISIBLE_DEVICES"] = ""

from .tokenizer import dependency_parse as uts_dependency_parse


def parse_clause(clause_id: int, clause: str) -> dict:
    """
    Parse one clause into a normalized JSON structure.

    TODO:
    - So khớp lại token index nếu underthesea đổi cách token hóa giữa chunking và parsing.
    - Thêm validation để phát hiện head index bất thường.
    """
    rows = uts_dependency_parse(clause)
    tokens = []

    for index, (token, head, deprel) in enumerate(rows, start=1):
        tokens.append(
            {
                "id": index,
                "text": token,
                "head": head,
                "deprel": deprel,
            }
        )

    return {
        "clause_id": clause_id,
        "text": clause,
        "tokens": tokens,
    }


def parse_clauses(clauses: list[str]) -> list[dict]:
    items: list[dict] = []
    for clause_id, clause in enumerate(clauses, start=1):
        try:
            items.append(parse_clause(clause_id, clause))
        except Exception as exc:  # noqa: BLE001
            items.append(
                {
                    "clause_id": clause_id,
                    "text": clause,
                    "error": str(exc),
                    "tokens": [],
                }
            )
    return items
