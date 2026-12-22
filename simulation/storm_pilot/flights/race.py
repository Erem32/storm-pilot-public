"""The race: rules, evolution and deep learning fly the same course at the same moment, in the same wind."""

from pathlib import Path

from storm_pilot.flights.record import record
from storm_pilot.flights.save import save_flight
from storm_pilot.pilots.brain import BrainPilot
from storm_pilot.pilots.rules import follow_rules
from storm_pilot.pilots.team import Team
from storm_pilot.senses.lasers import NORMAL
from storm_pilot.training.run import load_best
from storm_pilot.world.course import build_course

NAMES = ["Rules", "Evolution", "Deep learning"]


def save_race(name: str, evolution: str, rival: str, seed: int, gap: float, wind: float) -> Path:
    pilots = [follow_rules]
    for run in (evolution, rival):
        brain, sight = load_best(run)
        if sight is not NORMAL:
            raise SystemExit(f"{run} has other lasers than the rules, so it can't take part")
        pilots.append(BrainPilot(brain[None]))

    header, arrays = record(Team(pilots), build_course(seed, gap, wind), count=len(pilots), names=NAMES)
    for drone in header["watched"]:
        result = header["results"][drone["number"]]
        print(f"{drone['label']}: {result['ending']} after {result['metres']} m")
    return save_flight(name, {"pilot": "race", **header}, arrays)
