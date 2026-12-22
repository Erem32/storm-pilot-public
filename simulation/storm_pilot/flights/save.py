"""Writes flights into runs/. This folder is the only thing Python and the viewer share.

A flight is two files:
- flight.json is the header: everything that is easy to read as text, and a list of the arrays in the other file.
- flight.pack holds the big arrays, one after the other. pack.py explains how they are packed.
"""

import json
import os
import time
from pathlib import Path
from uuid import uuid4

import numpy as np

from storm_pilot.flights.pack import pack

# Another folder can be chosen from outside, for example when the program runs in a container.
RUNS = Path(os.environ.get("STORM_PILOT_RUNS", Path(__file__).resolve().parents[3] / "runs"))

TRIES = 40  # for writing a file, 0.05 seconds apart


def save_flight(name: str, header: dict, arrays: dict[str, np.ndarray], runs: Path = RUNS) -> Path:
    """Saves one flight in runs/<name>/. Call update_list afterwards, so the viewer finds it."""
    folder = runs / name
    folder.mkdir(parents=True, exist_ok=True)

    description, packed = pack(arrays)
    (folder / "flight.pack").write_bytes(packed)
    # The header comes last. As soon as it exists, the flight is complete.
    _write(folder / "flight.json", {"name": name, **header, "arrays": description})
    return folder


def update_list(runs: Path = RUNS) -> None:
    """runs/index.json lists all flights, the newest first."""
    flights = sorted(runs.glob("**/flight.json"), key=lambda path: path.stat().st_mtime, reverse=True)
    _write(runs / "index.json", {"flights": [path.parent.relative_to(runs).as_posix() for path in flights]})


def _write(path: Path, content: dict) -> None:
    """Writes to a second file and renames it, so nobody ever reads half a file.

    Several trainings can run at once and all of them write the list, so each second file gets its own name.
    """
    unfinished = path.with_name(f"{path.stem}-{uuid4().hex}.unfinished")
    unfinished.write_text(json.dumps(content), encoding="utf-8")
    for attempt in range(TRIES):
        try:
            unfinished.replace(path)
            return
        except PermissionError:  # Windows refuses while somebody reads the old file, for example the viewer
            if attempt == TRIES - 1:
                raise
            time.sleep(0.05)
