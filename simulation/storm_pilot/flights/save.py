"""Writes flights into runs/. This folder is the only thing Python and the viewer share."""

import json
from pathlib import Path

RUNS = Path(__file__).resolve().parents[3] / "runs"


def save_flight(name: str, header: dict, runs: Path = RUNS) -> Path:
    """Saves one flight as runs/<name>/flight.json and adds it to the list the viewer reads."""
    path = runs / name / "flight.json"
    _write(path, {"name": name, **header})
    update_list(runs)
    return path


def update_list(runs: Path = RUNS) -> None:
    """runs/index.json lists all flights, the newest first."""
    flights = sorted(runs.glob("**/flight.json"), key=lambda path: path.stat().st_mtime, reverse=True)
    _write(runs / "index.json", {"flights": [path.parent.relative_to(runs).as_posix() for path in flights]})


def _write(path: Path, content: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(content), encoding="utf-8")
