"""Writes files into runs/. This folder is the only thing Python and the viewer share."""

import json
from pathlib import Path

RUNS = Path(__file__).resolve().parents[3] / "runs"


def save_json(name: str, content: dict, folder: Path = RUNS) -> Path:
    path = folder / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(content), encoding="utf-8")
    return path
