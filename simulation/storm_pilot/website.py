"""Collects what the public page needs and puts it into viewer/public/data/. The page itself is in viewer/src/website/."""

import json
import shutil
from pathlib import Path

from storm_pilot.flights.save import RUNS

DATA = Path(__file__).resolve().parents[2] / "viewer" / "public" / "data"
STORY = [1, 10, 50, 150]  # the generations a visitor can choose


def publish(run: str, runs: Path = RUNS, data: Path = DATA) -> None:
    generations = [_copy_generation(runs / run, number, data) for number in STORY]
    (data / "results.json").write_text(json.dumps({"generations": generations}, indent=1), encoding="utf-8")


def _copy_generation(run: Path, number: int, data: Path) -> dict:
    """Copies one flight. Returns what the button for it says, counted from the flight itself."""
    flight = f"generation-{number:04}"
    shutil.copytree(run / flight, data / flight, dirs_exist_ok=True)
    results = json.loads((run / flight / "flight.json").read_text(encoding="utf-8"))["results"]
    finished = sum(result["ending"] == "finished" for result in results)
    return {"flight": flight, "number": number, "drones": len(results), "finished": finished}
