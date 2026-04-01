from __future__ import annotations

import importlib


def _spacy():
    try:
        return importlib.import_module("spacy")
    except ModuleNotFoundError as exc:
        raise RuntimeError("English backend requires `spacy` to be installed.") from exc


def get_nlp():
    spacy = _spacy()
    try:
        return spacy.load("en_core_web_sm")
    except OSError as exc:
        raise RuntimeError(
            "English backend requires spaCy model `en_core_web_sm`. "
            "Install it with `python -m spacy download en_core_web_sm`."
        ) from exc


def check_runtime() -> None:
    get_nlp()


def doc_to_tokens(doc) -> list[dict]:
    visible_tokens = [token for token in doc if not token.is_space]
    index_map = {token.i: idx for idx, token in enumerate(visible_tokens, start=1)}
    items: list[dict] = []

    for token in visible_tokens:
        head = 0 if token.dep_ == "ROOT" or token.head.i == token.i else index_map[token.head.i]
        items.append(
            {
                "id": index_map[token.i],
                "text": token.text,
                "head": head,
                "deprel": token.dep_,
            }
        )

    return items


def parse_clause(clause_id: int, clause: str) -> dict:
    doc = get_nlp()(clause)
    return {
        "clause_id": clause_id,
        "text": clause,
        "tokens": doc_to_tokens(doc),
    }


def parse_clauses(clauses: list[str]) -> list[dict]:
    nlp = get_nlp()
    items: list[dict] = []
    for clause_id, clause in enumerate(clauses, start=1):
        try:
            doc = nlp(clause)
            items.append(
                {
                    "clause_id": clause_id,
                    "text": clause,
                    "tokens": doc_to_tokens(doc),
                }
            )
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
