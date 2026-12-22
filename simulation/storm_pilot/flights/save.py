"""Writes flights into runs/. This folder is the only thing Python and the viewer share.

A flight is two files:
- flight.json is the header: everything that is easy to read as text, and a list of the arrays in the other file.
- flight.bin holds the big arrays, one after the other, as plain 32-bit numbers.
"""

import json
from pathlib import Path

import numpy as np

RUNS = Path(__file__).resolve().parents[3] / "runs"


def save_flight(name: str, header: dict, arrays: dict[str, np.ndarray], runs: Path = RUNS) -> Path:
    """Saves one flight in runs/<name>/ and adds it to the list the viewer reads."""
    folder = runs / name
    folder.mkdir(parents=True, exist_ok=True)

    (folder / "flight.bin").write_bytes(b"".join(array.astype("<f4").tobytes() for array in arrays.values()))
    shapes = [{"name": key, "shape": array.shape} for key, array in arrays.items()]
    _write(folder / "flight.json", {"name": name, **header, "arrays": shapes})
    update_list(runs)
    return folder


def update_list(runs: Path = RUNS) -> None:
    """runs/index.json lists all flights, the newest first."""
    flights = sorted(runs.glob("**/flight.json"), key=lambda path: path.stat().st_mtime, reverse=True)
    _write(runs / "index.json", {"flights": [path.parent.relative_to(runs).as_posix() for path in flights]})


def _write(path: Path, content: dict) -> None:
    path.write_text(json.dumps(content), encoding="utf-8")
