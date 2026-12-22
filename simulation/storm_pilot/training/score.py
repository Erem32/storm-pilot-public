"""Gives every brain a score: how many rooms it got through, on average over several courses."""

import numpy as np

from storm_pilot.flights.flight import FINISHED, Flight
from storm_pilot.pilots.brain import BrainPilot
from storm_pilot.senses.lasers import NORMAL, Sight
from storm_pilot.world.corridor import ROOM_LENGTH
from storm_pilot.world.course import Course


def score_brains(brains: np.ndarray, courses: list[Course], sight: Sight = NORMAL) -> tuple[np.ndarray, np.ndarray]:
    """Every brain flies every course. Returns the score of each brain, and which part of the courses it finished."""
    # One drone for every pair of brain and course: brain 0 on all courses, then brain 1 on all courses, and so on.
    brain_of = np.repeat(np.arange(len(brains)), len(courses))
    course_of = np.tile(np.arange(len(courses)), len(brains))

    flight = Flight(BrainPilot(brains, brain_of), courses, course_of, sight)
    while len(flight.numbers):
        flight.next_moment()
        flight.remove_ended()

    rooms = (flight.furthest / ROOM_LENGTH).reshape(len(brains), len(courses))
    finished = (flight.ending == FINISHED).reshape(len(brains), len(courses))
    return rooms.mean(axis=1), finished.mean(axis=1)
