from __future__ import annotations

import argparse
from pathlib import Path

from .clause_splitter import split_into_clauses
from .dependency_parser import parse_clauses
from .io_utils import read_text, write_json, write_lines, write_text
from .normalize import extract_candidate_paragraphs, normalize_text
from .tokenizer import UndertheseaUnavailableError
from .np_chunker import build_chunks_output


DEFAULT_INPUT = Path("input/raw_contracts_vi.txt")
DEFAULT_OUTPUT_DIR = Path("output")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Pipeline skeleton for NLP Assignment 1")
    parser.add_argument(
        "--input",
        type=Path,
        default=DEFAULT_INPUT,
        help="Đường dẫn input tiếng Việt chính.",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=DEFAULT_OUTPUT_DIR,
        help="Thư mục output cho Assignment 1.",
    )
    return parser


def run_pipeline(input_path: Path, output_dir: Path) -> None:
    raw_text = read_text(input_path)
    normalized_text = normalize_text(raw_text)
    paragraphs = extract_candidate_paragraphs(normalized_text)
    clauses = split_into_clauses(paragraphs)

    output_dir.mkdir(parents=True, exist_ok=True)
    debug_dir = output_dir / "debug"
    debug_dir.mkdir(parents=True, exist_ok=True)

    write_text(debug_dir / "normalized.txt", normalized_text)
    write_lines(debug_dir / "paragraphs.txt", paragraphs)
    write_lines(output_dir / "clauses.txt", clauses)

    # TODO:
    # - Thêm đánh số clause_id vào file debug để đối chiếu khi sửa luật.
    # - Log các câu bị tách quá nhiều hoặc quá ít.

    chunk_lines = build_chunks_output(clauses)
    write_lines(output_dir / "chunks.txt", chunk_lines)

    dependency_items = parse_clauses(clauses)
    write_json(output_dir / "dependency.json", dependency_items)

    print(f"Input: {input_path}")
    print(f"Paragraphs: {len(paragraphs)}")
    print(f"Clauses: {len(clauses)}")
    print(f"Outputs written to: {output_dir}")


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    try:
        run_pipeline(args.input, args.output_dir)
    except UndertheseaUnavailableError as exc:
        print(f"[ERROR] {exc}")
        print("[HINT] Chunking cần `underthesea`; dependency parsing thường cần `underthesea[deep]`.")
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
