"""The final table: rules, evolution and deep learning on courses that nobody has ever used before.

It can only be made once. If you look at the result, improve a pilot and measure again, the courses aren't new any more, and
the pilot may only be good at these. That is why everything else is measured on other courses.
"""

import json
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from storm_pilot.flights.measure import EASY, FINAL, MEDIUM, TIGHT, measure_pilot
from storm_pilot.flights.save import RUNS
from storm_pilot.pilots.brain import BrainPilot
from storm_pilot.pilots.rules import follow_rules
from storm_pilot.senses.lasers import NORMAL
from storm_pilot.training.run import load_best

TABLE = RUNS / "final" / "table.json"
COURSES = 400
GAPS = {"easy": EASY, "medium": MEDIUM, "tight": TIGHT}
WINDS = {"calm": 0, "storm": 10}  # metres per second


def make_final_table(evolution: list[str], rival: list[str], processes: int) -> dict:
    """evolution and rival are training runs. Returns [method][wind][gap] with one number for each run."""
    if TABLE.exists():
        raise SystemExit(f"{TABLE} already exists. The final courses may only be used once.")
    methods = {"rules": ["rules"], "evolution": evolution, "deep learning": rival}
    jobs = [(run, wind, gap) for runs in methods.values() for run in runs for wind in WINDS for gap in GAPS]
    with ProcessPoolExecutor(processes) as pool:
        finished = dict(zip(jobs, pool.map(_measure, *zip(*jobs))))
    table = {
        method: {wind: {gap: [finished[run, wind, gap] for run in runs] for gap in GAPS} for wind in WINDS}
        for method, runs in methods.items()
    }
    TABLE.parent.mkdir(parents=True, exist_ok=True)
    TABLE.write_text(json.dumps({"courses": COURSES, "runs": methods, "finished": table}, indent=1), encoding="utf-8")
    return table


def show(table: dict) -> None:
    for wind in WINDS:
        print(f"\n{wind:28}" + "".join(f"{gap:>24}" for gap in GAPS))
        for method, results in table.items():
            cells = [_middle(results[wind][gap]) for gap in GAPS]
            print(f"  {method:26}" + "".join(f"{cell:>24}" for cell in cells))


def _measure(run: str, wind: str, gap: str) -> float:
    pilot, sight = follow_rules, NORMAL
    if run != "rules":
        brain, sight = load_best(run)
        pilot = BrainPilot(brain[None], brain_of=np.zeros(COURSES, int))
    return measure_pilot(pilot, GAPS[gap], COURSES, first_seed=FINAL, sight=sight, wind=WINDS[wind]).finished


def _middle(numbers: list[float]) -> str:
    if len(numbers) == 1:
        return f"{numbers[0]:.1%}"
    return f"{np.median(numbers):.1%} ({min(numbers):.0%} to {max(numbers):.0%})"
