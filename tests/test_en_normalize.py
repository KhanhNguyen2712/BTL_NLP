from __future__ import annotations

import unittest

from src.languages.en.normalize import extract_candidate_paragraphs
from src.languages.en.normalize import normalize_text
from src.languages.en.normalize import protect_legal_numbering
from src.languages.en.normalize import restore_legal_numbering


class EnglishNormalizeTests(unittest.TestCase):
    def test_protects_clause_references(self) -> None:
        text = "See Clause 1.2 and Section 3.1."
        protected, replacements = protect_legal_numbering(text)
        restored = restore_legal_numbering(protected, replacements)

        self.assertNotEqual(protected, text)
        self.assertEqual(restored, text)

    def test_extracts_contentful_paragraphs(self) -> None:
        text = normalize_text(
            """
            ARTICLE 1: SUBJECT

            1.1. Party A agrees to lease the Property to Party B.
            Start date: 01/01/2026
            """
        )
        paragraphs = extract_candidate_paragraphs(text)
        self.assertEqual(paragraphs, ["1.1. Party A agrees to lease the Property to Party B."])

    def test_skips_signature_representative_lines(self) -> None:
        text = normalize_text(
            """
            ARTICLE 12. GENERAL PROVISIONS

            This Contract is signed by the authorized representatives of the Parties on the date stated at the beginning.

            REPRESENTATIVES OF PARTY A
            (Signature and seal)

            REPRESENTATIVES OF PARTY B
            (Signature and seal)
            """
        )
        paragraphs = extract_candidate_paragraphs(text)
        self.assertEqual(
            paragraphs,
            ["This Contract is signed by the authorized representatives of the Parties on the date stated at the beginning."],
        )
