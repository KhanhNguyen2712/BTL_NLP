from __future__ import annotations

import importlib
import sys
import types
import unittest
from unittest.mock import patch


fake_underthesea = types.SimpleNamespace(
    chunk=lambda _text: [],
    word_tokenize=lambda text: text.split(),
    pos_tag=lambda _text: [],
    dependency_parse=lambda _text: [],
)
sys.modules.setdefault("underthesea", fake_underthesea)

np_chunker = importlib.import_module("src.np_chunker")
chunk_rows_to_iob_rows = np_chunker.chunk_rows_to_iob_rows
clause_to_iob_rows = np_chunker.clause_to_iob_rows
split_chunk_text = np_chunker.split_chunk_text


class SplitChunkTextTests(unittest.TestCase):
    def test_splits_joined_tokens_by_underscore(self) -> None:
        self.assertEqual(split_chunk_text("toan_bo tien_thue"), ["toan", "bo", "tien", "thue"])

    def test_keeps_space_separated_words(self) -> None:
        self.assertEqual(split_chunk_text("Bên B"), ["Bên", "B"])


class ChunkRowsToIobRowsTests(unittest.TestCase):
    def test_consecutive_b_np_chunks_are_collapsed_into_one_np_span(self) -> None:
        chunk_rows = [
            ("Bên", "N", "B-NP"),
            ("B", "Np", "B-NP"),
            ("sẽ", "R", "O"),
            ("toàn_bộ", "L", "B-NP"),
            ("tiền", "N", "B-NP"),
            ("thuê", "V", "B-VP"),
        ]

        expected = [
            ("Bên", "B-NP"),
            ("B", "I-NP"),
            ("sẽ", "O"),
            ("toàn", "B-NP"),
            ("bộ", "I-NP"),
            ("tiền", "I-NP"),
            ("thuê", "I-NP"),
        ]

        self.assertEqual(chunk_rows_to_iob_rows(chunk_rows), expected)

    def test_i_np_is_kept_inside_existing_np_span(self) -> None:
        chunk_rows = [
            ("Giấy_chứng_nhận", "N", "B-NP"),
            ("quyền_sử_dụng_đất", "N", "I-NP"),
            ("cấp", "V", "B-VP"),
        ]

        expected = [
            ("Giấy", "B-NP"),
            ("chứng", "I-NP"),
            ("nhận", "I-NP"),
            ("quyền", "I-NP"),
            ("sử", "I-NP"),
            ("dụng", "I-NP"),
            ("đất", "I-NP"),
            ("cấp", "O"),
        ]

        self.assertEqual(chunk_rows_to_iob_rows(chunk_rows), expected)

    def test_non_np_chunks_are_mapped_to_o(self) -> None:
        chunk_rows = [
            ("thanh_toán", "V", "B-VP"),
            ("đúng_hạn", "A", "B-AP"),
            (".", "CH", "O"),
        ]

        expected = [
            ("thanh", "O"),
            ("toán", "O"),
            ("đúng", "O"),
            ("hạn", "O"),
            (".", "O"),
        ]

        self.assertEqual(chunk_rows_to_iob_rows(chunk_rows), expected)

    def test_vp_can_extend_np_for_legal_nominal_phrase_pairs(self) -> None:
        chunk_rows = [
            ("quyền", "N", "B-NP"),
            ("sử_dụng", "V", "B-VP"),
            ("đất", "N", "B-NP"),
        ]

        expected = [
            ("quyền", "B-NP"),
            ("sử", "I-NP"),
            ("dụng", "I-NP"),
            ("đất", "I-NP"),
        ]

        self.assertEqual(chunk_rows_to_iob_rows(chunk_rows), expected)

    def test_unknown_vp_does_not_extend_np(self) -> None:
        chunk_rows = [
            ("tiền", "N", "B-NP"),
            ("trả", "V", "B-VP"),
        ]

        expected = [
            ("tiền", "B-NP"),
            ("trả", "O"),
        ]

        self.assertEqual(chunk_rows_to_iob_rows(chunk_rows), expected)


class ClauseToIobRowsTests(unittest.TestCase):
    @patch("src.np_chunker.uts_chunk")
    def test_clause_to_iob_rows_uses_chunk_post_processing_rules(self, mock_chunk) -> None:
        mock_chunk.return_value = [
            ("Bên", "N", "B-NP"),
            ("A", "Np", "B-NP"),
            ("thanh_toán", "V", "B-VP"),
            ("tiền_thuê", "N", "B-NP"),
        ]

        expected = [
            ("Bên", "B-NP"),
            ("A", "I-NP"),
            ("thanh", "O"),
            ("toán", "O"),
            ("tiền", "B-NP"),
            ("thuê", "I-NP"),
        ]

        self.assertEqual(clause_to_iob_rows("dummy clause"), expected)


if __name__ == "__main__":
    unittest.main()
