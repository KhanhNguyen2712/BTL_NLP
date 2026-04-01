from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from src.pipeline.runner import main
from src.pipeline.runner import run_language
from src.pipeline.types import LanguageBackend


def make_backend(default_input: Path) -> LanguageBackend:
    return LanguageBackend(
        code="fake",
        default_input=default_input,
        normalize_text=lambda text: text.strip(),
        extract_candidate_paragraphs=lambda text: [text],
        split_into_clauses=lambda paragraphs: list(paragraphs),
        build_chunks_output=lambda clauses: [f"{clause} O" for clause in clauses],
        parse_clauses=lambda clauses: [{"clause_id": idx, "text": clause, "tokens": []} for idx, clause in enumerate(clauses, start=1)],
        check_runtime=None,
    )


class RunnerTests(unittest.TestCase):
    def test_run_language_writes_into_language_subdirectory(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            tmpdir_path = Path(tmpdir)
            input_path = tmpdir_path / "input.txt"
            input_path.write_text("Clause one.", encoding="utf-8")

            with patch("src.pipeline.runner.get_backend", return_value=make_backend(input_path)):
                run_language("vi", input_path, tmpdir_path / "output")

            self.assertTrue((tmpdir_path / "output" / "vi" / "clauses.txt").exists())
            self.assertTrue((tmpdir_path / "output" / "vi" / "chunks.txt").exists())
            self.assertTrue((tmpdir_path / "output" / "vi" / "dependency.json").exists())
            self.assertTrue((tmpdir_path / "output" / "vi" / "debug" / "normalized.txt").exists())

    def test_main_skips_missing_language_input(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            tmpdir_path = Path(tmpdir)
            input_vi = tmpdir_path / "raw_contracts_vi.txt"
            input_vi.write_text("Clause one.", encoding="utf-8")
            input_en = tmpdir_path / "raw_contracts_en.txt"

            with patch("src.pipeline.runner.run_language") as mock_run_language:
                argv = [
                    "pipeline_assignment1.py",
                    "--langs",
                    "vi,en",
                    "--input-vi",
                    str(input_vi),
                    "--input-en",
                    str(input_en),
                    "--output-dir",
                    str(tmpdir_path / "output"),
                ]
                with patch.object(sys, "argv", argv):
                    exit_code = main()

            self.assertEqual(exit_code, 0)
            mock_run_language.assert_called_once()
            self.assertEqual(mock_run_language.call_args.args[0], "vi")
