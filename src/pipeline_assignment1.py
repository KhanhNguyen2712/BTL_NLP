from pathlib import Path

from .pipeline.runner import build_parser
from .pipeline.runner import main
from .pipeline.runner import run_language


def run_pipeline(input_path: Path, output_dir: Path) -> None:
    run_language("vi", input_path, output_dir)


__all__ = ["build_parser", "main", "run_language", "run_pipeline"]
