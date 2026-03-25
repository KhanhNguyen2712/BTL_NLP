from __future__ import annotations

import json
from pathlib import Path
from typing import Iterable


def ensure_parent_dir(path: str | Path) -> Path:
    file_path = Path(path)
    file_path.parent.mkdir(parents=True, exist_ok=True)
    return file_path


def read_text(path: str | Path) -> str:
    return Path(path).read_text(encoding="utf-8-sig")


def write_text(path: str | Path, content: str) -> None:
    file_path = ensure_parent_dir(path)
    file_path.write_text(content, encoding="utf-8")


def write_lines(path: str | Path, lines: Iterable[str]) -> None:
    content = "\n".join(line.rstrip() for line in lines).rstrip() + "\n"
    write_text(path, content)


def write_json(path: str | Path, data: object) -> None:
    file_path = ensure_parent_dir(path)
    file_path.write_text(
        json.dumps(data, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
