"""How many courses are possible at all? The cheating pilot tries them. See pilots/cheat.py."""

from concurrent.futures import ProcessPoolExecutor
from itertools import repeat

import numpy as np

from storm_pilot.flights.flight import FINISHED
from storm_pilot.flights.measure import CHECKING, EASY, MEDIUM, TIGHT
from storm_pilot.pilots.cheat import Cheat
from storm_pilot.world.course import build_course
from storm_pilot.world.wind import BREEZE, STORM

AT_ONCE = 20  # courses per job


def what_is_possible(count: int, processes: int) -> dict[tuple[float, float], float]:
    """Returns which part of the courses the cheat finishes, for every wind and gap."""
    results = {}
    with ProcessPoolExecutor(processes) as pool:
        for gap in (EASY, MEDIUM, TIGHT):
            jobs = list(pool.map(_try, repeat(gap), range(0, count, AT_ONCE)))
            for number, wind in enumerate((0, BREEZE, STORM)):
                results[wind, gap] = float(np.mean([job[number] for job in jobs]))
    return results


def _try(gap: float, first: int) -> list[float]:
    """The finished part in calm air, in a breeze and in a storm. The path is the same, so it is planned only once."""
    seeds = range(CHECKING + first, CHECKING + first + AT_ONCE)
    cheat = Cheat([build_course(seed, gap) for seed in seeds])
    flights = [cheat.fly([build_course(seed, gap, wind) for seed in seeds]) for wind in (0, BREEZE, STORM)]
    return [float((flight.ending == FINISHED).mean()) for flight in flights]
