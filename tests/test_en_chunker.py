from __future__ import annotations

import types
import unittest
from unittest.mock import patch

import src.languages.en.chunker as en_chunker
from src.languages.en.chunker import apply_legal_np_overrides
from src.languages.en.chunker import tagged_tokens_to_iob_rows


class EnglishChunkerTests(unittest.TestCase):
    def test_apply_legal_np_overrides_marks_notice_of_termination(self) -> None:
        rows = [("notice", "O"), ("of", "O"), ("termination", "O")]
        self.assertEqual(
            apply_legal_np_overrides(rows),
            [("notice", "B-NP"), ("of", "I-NP"), ("termination", "I-NP")],
        )

    def test_tagged_tokens_to_iob_rows_maps_non_np_to_o(self) -> None:
        fake_parser = types.SimpleNamespace(parse=lambda tagged_tokens: tagged_tokens)
        fake_nltk = types.SimpleNamespace(RegexpParser=lambda grammar: fake_parser)
        fake_chunk = types.SimpleNamespace(
            tree2conlltags=lambda _tree: [
                ("Party", "NNP", "B-NP"),
                ("A", "NNP", "I-NP"),
                ("shall", "MD", "B-VP"),
            ]
        )

        with patch.object(en_chunker, "_nltk_chunk", return_value=fake_chunk):
            with patch.object(en_chunker.importlib, "import_module", return_value=fake_nltk):
                rows = tagged_tokens_to_iob_rows([("Party", "NNP"), ("A", "NNP"), ("shall", "MD")])
        self.assertEqual(rows, [("Party", "B-NP"), ("A", "I-NP"), ("shall", "O")])
