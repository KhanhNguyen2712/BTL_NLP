from __future__ import annotations

import argparse
from pathlib import Path

from ..io_utils import read_text
from ..io_utils import write_json
from ..io_utils import write_lines
from ..io_utils import write_text
from .config import DEFAULT_INPUTS
from .config import DEFAULT_LANGS
from .config import DEFAULT_OUTPUT_DIR
from .config import get_backend
from .config import parse_langs


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Assignment 1 multilingual pipeline")
    parser.add_argument(
        "--langs",
        default=",".join(DEFAULT_LANGS),
        help="Comma-separated languages to run. Supported: vi,en.",
    )
    parser.add_argument(
        "--input-vi",
        type=Path,
        default=DEFAULT_INPUTS["vi"],
        help="Path to Vietnamese contracts input.",
    )
    parser.add_argument(
        "--input-en",
        type=Path,
        default=DEFAULT_INPUTS["en"],
        help="Path to English contracts input.",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=DEFAULT_OUTPUT_DIR,
        help="Base output directory. Results are written under output/<lang>/.",
    )
    return parser


def resolve_input_path(args: argparse.Namespace, lang: str) -> Path:
    return getattr(args, f"input_{lang}")


def run_language(lang: str, input_path: Path, base_output_dir: Path) -> None:
    backend = get_backend(lang)
    if backend.check_runtime is not None:
        backend.check_runtime()

    raw_text = read_text(input_path)
    normalized_text = backend.normalize_text(raw_text)
    paragraphs = backend.extract_candidate_paragraphs(normalized_text)
    clauses = backend.split_into_clauses(paragraphs)

    output_dir = base_output_dir / lang
    debug_dir = output_dir / "debug"
    output_dir.mkdir(parents=True, exist_ok=True)
    debug_dir.mkdir(parents=True, exist_ok=True)

    write_text(debug_dir / "normalized.txt", normalized_text)
    write_lines(debug_dir / "paragraphs.txt", paragraphs)
    write_lines(output_dir / "clauses.txt", clauses)
    write_lines(output_dir / "chunks.txt", backend.build_chunks_output(clauses))
    write_json(output_dir / "dependency.json", backend.parse_clauses(clauses))

    print(f"[{lang}] Input: {input_path}")
    print(f"[{lang}] Paragraphs: {len(paragraphs)}")
    print(f"[{lang}] Clauses: {len(clauses)}")
    print(f"[{lang}] Output: {output_dir}")


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    langs = parse_langs(args.langs)
    failures: list[str] = []
    successes = 0

    for lang in langs:
        input_path = resolve_input_path(args, lang)
        if not input_path.exists():
            print(f"[{lang}] Skip: input not found at {input_path}")
            continue

        try:
            run_language(lang, input_path, args.output_dir)
            successes += 1
        except Exception as exc:  # noqa: BLE001
            failures.append(lang)
            print(f"[{lang}] ERROR: {exc}")

    if failures:
        return 1
    if successes == 0:
        print("No language pipelines were executed.")
        return 1
    return 0
