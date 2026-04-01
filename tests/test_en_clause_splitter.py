from __future__ import annotations

import unittest
from unittest.mock import patch

from src.languages.en import clause_splitter


class EnglishClauseSplitterTests(unittest.TestCase):
    @patch("src.languages.en.clause_splitter.sent_tokenize")
    def test_split_sentences_restores_legal_references(self, mock_sent_tokenize) -> None:
        mock_sent_tokenize.return_value = ["See __LEGAL_REF_0__ for details."]
        sentences = clause_splitter.split_sentences("See Clause 1.2 for details.")
        self.assertEqual(sentences, ["See Clause 1.2 for details."])

    def test_split_on_markers_keeps_provided_that_clause(self) -> None:
        sentence = "Party A shall refund the deposit provided that Party B returns the Property."
        clauses = clause_splitter._split_on_markers(sentence)
        self.assertEqual(len(clauses), 2)
        self.assertEqual(clauses[0], "Party A shall refund the deposit")
        self.assertEqual(clauses[1], "provided that Party B returns the Property.")
