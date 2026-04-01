from __future__ import annotations

from typing import Iterable

import importlib

from .tokenizer import pos_tag
from .tokenizer import word_tokenize


LEGAL_NP_PATTERNS = {
    ("party", "a"),
    ("party", "b"),
    ("both", "parties"),
    ("security", "deposit"),
    ("lease", "term"),
    ("notice", "period"),
    ("leased", "premises"),
    ("notice", "of", "termination"),
}

NP_GRAMMAR = r"""
    NP: {<DT|PRP\$|CD>?<RB.*>*<JJ.*|VBN|VBG>*<NN.*|NNP|NNPS>+}
        {<NNP|NNPS>+}
        {<NP><IN><NP>}
"""


def _nltk_chunk():
    try:
        return importlib.import_module("nltk.chunk")
    except ModuleNotFoundError as exc:
        raise RuntimeError("English backend requires `nltk` to be installed.") from exc


def tagged_tokens_to_iob_rows(tagged_tokens: list[tuple[str, str]]) -> list[tuple[str, str]]:
    nltk = importlib.import_module("nltk")
    parser = nltk.RegexpParser(NP_GRAMMAR)
    tree = parser.parse(tagged_tokens)
    conll_rows = _nltk_chunk().tree2conlltags(tree)
    rows = [(token, label if label.endswith("NP") else "O") for token, _tag, label in conll_rows]
    return apply_legal_np_overrides(rows)


def apply_legal_np_overrides(rows: list[tuple[str, str]]) -> list[tuple[str, str]]:
    rewritten = list(rows)
    lowered_tokens = [token.lower() for token, _ in rewritten]

    for pattern in sorted(LEGAL_NP_PATTERNS, key=len, reverse=True):
        size = len(pattern)
        for start in range(0, len(rewritten) - size + 1):
            if tuple(lowered_tokens[start : start + size]) != pattern:
                continue
            for offset in range(size):
                label = "B-NP" if offset == 0 else "I-NP"
                rewritten[start + offset] = (rewritten[start + offset][0], label)

    return rewritten


def clause_to_iob_rows(clause: str) -> list[tuple[str, str]]:
    tokens = word_tokenize(clause)
    tagged_tokens = pos_tag(tokens)
    return tagged_tokens_to_iob_rows(tagged_tokens)


def build_chunks_output(clauses: list[str]) -> list[str]:
    output_lines: list[str] = []
    for clause in clauses:
        for token, label in clause_to_iob_rows(clause):
            output_lines.append(f"{token} {label}")
        output_lines.append("")
    if output_lines and output_lines[-1] == "":
        output_lines.pop()
    return output_lines
