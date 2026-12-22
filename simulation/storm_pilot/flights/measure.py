"""Lets a pilot fly many courses it has never seen and counts how often it finishes."""

from dataclasses import dataclass

import numpy as np

from storm_pilot.flights.flight import ENDINGS, FINISHED, Flight
from storm_pilot.world.corridor import ROOM_LENGTH
from storm_pilot.world.course import build_course

EASY, MEDIUM, TIGHT = 3.2, 2.5, 1.8  # metres

# Separate sets of courses, so nobody is ever tested on a course they practised.
TRAINING = 0  # seeds from 0 to 899,999
CHECKING = 1_000_000  # for comparing versions while we work
CHOOSING = 1_500_000  # for choosing the best brain of a training run
FINAL = 2_000_000  # only once, at the very end
SHOW = 3_000_000  # the course you watch in the viewer


@dataclass
class Score:
    finished: float  # part of the courses, 0 to 1
    rooms: float  # how many rooms it got through on average
    endings: dict[str, int]


def measure_pilot(pilot, gap: float, courses: int = 200, first_seed: int = CHECKING) -> Score:
    """One drone on each course. The pilot must treat all of them the same, whatever their number."""
    flight = Flight(pilot, [build_course(first_seed + i, gap) for i in range(courses)], np.arange(courses))
    while len(flight.numbers):
        flight.next_moment()
        flight.remove_ended()
    return Score(
        finished=float((flight.ending == FINISHED).mean()),
        rooms=float((flight.furthest / ROOM_LENGTH).mean()),
        endings={name: int((flight.ending == number).sum()) for number, name in enumerate(ENDINGS) if number},
    )
