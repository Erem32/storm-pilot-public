"""Lets a pilot fly many courses it has never seen and counts how often it finishes."""

from dataclasses import dataclass

import numpy as np

from storm_pilot.flights.flight import FINISHED, Flight
from storm_pilot.senses.lasers import NORMAL, Sight
from storm_pilot.world.corridor import ROOM_LENGTH, ROOMS
from storm_pilot.world.course import Course, build_course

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
    lost_at: dict[str, float]  # for every kind of obstacle: which part of the drones that reached it got no further


def measure_pilot(
    pilot, gap: float, courses: int = 200, first_seed: int = CHECKING, sight: Sight = NORMAL, wind: float = 0
) -> Score:
    """One drone on each course. The pilot must treat all of them the same, whatever their number."""
    all_courses = [build_course(first_seed + number, gap, wind) for number in range(courses)]
    flight = Flight(pilot, all_courses, np.arange(courses), sight)
    while len(flight.numbers):
        flight.next_moment()
        flight.remove_ended()
    return Score(
        finished=float((flight.ending == FINISHED).mean()),
        rooms=float((flight.furthest / ROOM_LENGTH).mean()),
        lost_at=_lost_at(flight, all_courses),
    )


def _lost_at(flight: Flight, courses: list[Course]) -> dict[str, float]:
    obstacles = np.array([course.obstacles for course in courses])  # [course, room]
    rooms = np.arange(ROOMS)
    last_room = np.minimum(flight.furthest // ROOM_LENGTH, ROOMS - 1)[:, None]
    reached = rooms <= last_room
    lost = (rooms == last_room) & (flight.ending != FINISHED)[:, None]
    return {
        str(kind): float(lost[obstacles == kind].sum() / max(1, reached[obstacles == kind].sum()))
        for kind in np.unique(obstacles)
        if kind
    }
