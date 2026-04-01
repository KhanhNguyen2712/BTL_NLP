from __future__ import annotations

import types
import unittest

from src.languages.en.dependency import doc_to_tokens


def make_token(i: int, text: str, dep_: str, head_i: int) -> types.SimpleNamespace:
    token = types.SimpleNamespace()
    token.i = i
    token.text = text
    token.dep_ = dep_
    token.is_space = False
    token.head = types.SimpleNamespace(i=head_i)
    return token


class EnglishDependencyTests(unittest.TestCase):
    def test_doc_to_tokens_maps_root_head_to_zero(self) -> None:
        tokens = [
            make_token(0, "Party", "nsubj", 2),
            make_token(1, "A", "flat", 0),
            make_token(2, "agrees", "ROOT", 2),
        ]

        rows = doc_to_tokens(tokens)
        self.assertEqual(rows[2]["head"], 0)
        self.assertEqual(rows[0]["head"], 3)
        self.assertEqual(rows[1]["head"], 1)
