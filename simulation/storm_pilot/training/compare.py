"""Answers a question with many training runs, for example: do the lasers matter?

One run proves nothing, because luck plays a big part. So every version is trained several times with different seeds, and
we look at all the results.
"""

import json
from dataclasses import asdict

import numpy as np

from storm_pilot.flights.measure import EASY, MEDIUM, TIGHT, measure_pilot
from storm_pilot.flights.save import RUNS
from storm_pilot.pilots.brain import BrainPilot
from storm_pilot.training.run import Settings, load_best, train

GAPS = {"easy": EASY, "medium": MEDIUM, "tight": TIGHT}
COURSES = 200
SIGHTS_TABLE = RUNS / "sights" / "table.json"


def compare_sights(seeds: int, generations: int, processes: int) -> None:
    """Trains blindfolded drones, normal ones, and drones with more lasers. Continues where it stopped."""
    results = {}
    for sight in ("blindfold", "normal", "more"):
        results[sight] = []
        for seed in range(1, seeds + 1):
            settings = Settings(
                name=f"sights/{sight}-{seed}",
                seed=seed,
                generations=generations,
                sight=sight,
                show=seed == 1,
                processes=processes,
            )
            results[sight].append(_train_and_measure(settings))
        _print_table(results)
    SIGHTS_TABLE.write_text(json.dumps(results, indent=1), encoding="utf-8")


def _train_and_measure(settings: Settings) -> dict[str, dict]:
    """The best brain's score for every gap. It is saved, so a stopped comparison can go on later."""
    folder = RUNS / settings.name
    saved = folder / "measured.json"
    if not saved.exists():
        print(f"--- {settings.name}", flush=True)
        if not (folder / "best.npy").exists():
            train(settings)
        best, sight = load_best(settings.name)
        pilot = BrainPilot(best[None], brain_of=np.zeros(COURSES, int))
        scores = {name: asdict(measure_pilot(pilot, gap, COURSES, sight=sight)) for name, gap in GAPS.items()}
        saved.write_text(json.dumps(scores), encoding="utf-8")
    return json.loads(saved.read_text(encoding="utf-8"))


def _print_table(results: dict[str, list[dict[str, dict]]]) -> None:
    """The middle result of all runs, with the worst and the best one behind it."""
    print(f"\n{'':10}" + "".join(f"{name:>22}" for name in GAPS))
    for sight, runs in results.items():
        cells = []
        for name in GAPS:
            numbers = [run[name]["finished"] for run in runs]
            cells.append(f"{np.median(numbers):.0%} ({min(numbers):.0%} to {max(numbers):.0%})")
        print(f"{sight:10}" + "".join(f"{cell:>22}" for cell in cells), flush=True)
