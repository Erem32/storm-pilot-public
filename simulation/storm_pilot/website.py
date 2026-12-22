"""Collects what the public page needs and puts it into viewer/public/data/. The page itself is in viewer/src/website/."""

import json
import shutil
from pathlib import Path

from storm_pilot import final
from storm_pilot.final import GAPS
from storm_pilot.flights.measure import measure_pilot
from storm_pilot.flights.save import RUNS
from storm_pilot.pilots.rules import follow_rules
from storm_pilot.senses.lasers import NORMAL
from storm_pilot.training.compare import SIGHTS_TABLE
from storm_pilot.training.run import load_best

DATA = Path(__file__).resolve().parents[2] / "viewer" / "public" / "data"
VIDEO = RUNS / "videos" / "learning-small.mp4"
CHAMPION = RUNS / "after"  # the champion's swarm in the storm
STORY = [1, 10, 50, 150]  # the generations a visitor can choose
COURSES = 400


def publish(run: str) -> None:
    """Takes the best brain and four generations of a training run, the comparisons and the champion's flight."""
    needed = {
        SIGHTS_TABLE: "run compare-sights",
        VIDEO: "open /film.html?film=learning in the viewer",
        final.TABLE: "run final",
        CHAMPION: "record the champion with fly --name after",
    }
    for file, how in needed.items():
        if not file.exists():
            raise SystemExit(f"{file} is missing. To make it, {how}.")
    pilot, sight = load_best(run)
    results = {
        "generations": copy_generations(RUNS / run, DATA),
        "courses": COURSES,
        "gaps": GAPS,
        "ai": _finished(pilot, sight),
        "rules": _finished(follow_rules, NORMAL),
        "champion": copy_flight(CHAMPION, DATA / "champion"),
        "final": _by_run(json.loads(final.TABLE.read_text(encoding="utf-8"))["finished"]),
        "sights": _only_finished(json.loads(SIGHTS_TABLE.read_text(encoding="utf-8"))),
    }
    shutil.copy(VIDEO, DATA / "learning.mp4")  # for devices that can't show 3D
    (DATA / "results.json").write_text(json.dumps(results, indent=1), encoding="utf-8")


def copy_generations(run: Path, data: Path) -> list[dict]:
    """Copies the flights. Returns what the button for each one says, counted from the flight itself."""
    buttons = []
    for number in STORY:
        flight = f"generation-{number:04}"
        buttons.append({"number": number, **copy_flight(run / flight, data / flight)})
    return buttons


def copy_flight(flight: Path, to: Path) -> dict:
    """Copies one flight. Returns what its button says."""
    shutil.copytree(flight, to, dirs_exist_ok=True)
    results = json.loads((flight / "flight.json").read_text(encoding="utf-8"))["results"]
    finished = sum(result["ending"] == "finished" for result in results)
    return {"flight": to.name, "drones": len(results), "finished": finished}


def _by_run(table: dict) -> dict:
    """The page wants [wind][method] with the three gaps of every run together, like everywhere else on the page."""
    return {
        wind: {
            method: [dict(zip(GAPS, run)) for run in zip(*(results[wind][gap] for gap in GAPS))]
            for method, results in table.items()
        }
        for wind in final.WINDS
    }


def _finished(pilot, sight) -> dict[str, float]:
    return {name: measure_pilot(pilot, gap, COURSES, sight=sight).finished for name, gap in GAPS.items()}


def _only_finished(table: dict[str, list[dict]]) -> dict[str, list[dict[str, float]]]:
    """The page doesn't need the other numbers of the comparison."""
    return {sight: [{gap: score["finished"] for gap, score in run.items()} for run in runs] for sight, runs in table.items()}
