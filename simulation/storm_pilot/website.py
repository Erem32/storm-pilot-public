"""Collects what the public page needs and puts it into viewer/public/data/. The page itself is in viewer/src/website/."""

import json
import shutil
from pathlib import Path

import numpy as np

from storm_pilot.flights.measure import EASY, MEDIUM, TIGHT, measure_pilot
from storm_pilot.flights.save import RUNS
from storm_pilot.pilots.brain import BrainPilot
from storm_pilot.pilots.rules import follow_rules
from storm_pilot.senses.lasers import NORMAL
from storm_pilot.training.compare import SIGHTS_TABLE
from storm_pilot.training.run import load_best

DATA = Path(__file__).resolve().parents[2] / "viewer" / "public" / "data"
VIDEO = RUNS / "videos" / "learning-small.mp4"
STORY = [1, 10, 50, 150]  # the generations a visitor can choose
GAPS = {"easy": EASY, "medium": MEDIUM, "tight": TIGHT}
COURSES = 400


def publish(run: str) -> None:
    """Takes the best brain and four generations of a training run, and the comparison of the lasers."""
    for file, how in [(SIGHTS_TABLE, "run compare-sights"), (VIDEO, "open /film.html?film=learning in the viewer")]:
        if not file.exists():
            raise SystemExit(f"{file} is missing. To make it, {how}.")
    brain, sight = load_best(run)
    results = {
        "generations": copy_generations(RUNS / run, DATA),
        "courses": COURSES,
        "gaps": GAPS,
        "ai": _finished(BrainPilot(brain[None], brain_of=np.zeros(COURSES, int)), sight),
        "rules": _finished(follow_rules, NORMAL),
        "sights": _only_finished(json.loads(SIGHTS_TABLE.read_text(encoding="utf-8"))),
    }
    shutil.copy(VIDEO, DATA / "learning.mp4")  # for devices that can't show 3D
    (DATA / "results.json").write_text(json.dumps(results, indent=1), encoding="utf-8")


def copy_generations(run: Path, data: Path) -> list[dict]:
    """Copies the flights. Returns what the button for each one says, counted from the flight itself."""
    buttons = []
    for number in STORY:
        flight = f"generation-{number:04}"
        shutil.copytree(run / flight, data / flight, dirs_exist_ok=True)
        results = json.loads((run / flight / "flight.json").read_text(encoding="utf-8"))["results"]
        finished = sum(result["ending"] == "finished" for result in results)
        buttons.append({"flight": flight, "number": number, "drones": len(results), "finished": finished})
    return buttons


def _finished(pilot, sight) -> dict[str, float]:
    return {name: measure_pilot(pilot, gap, COURSES, sight=sight).finished for name, gap in GAPS.items()}


def _only_finished(table: dict[str, list[dict]]) -> dict[str, list[dict[str, float]]]:
    """The page doesn't need the other numbers of the comparison."""
    return {sight: [{gap: score["finished"] for gap, score in run.items()} for run in runs] for sight, runs in table.items()}
