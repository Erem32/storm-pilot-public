import numpy as np
import pytest

from storm_pilot.flights.record import record
from storm_pilot.pilots.brain import BrainPilot, random_brains
from storm_pilot.training.score import score_brains
from storm_pilot.world.course import build_course


def test_the_score_is_the_average_distance_in_rooms():
    brains = random_brains(20, np.random.default_rng(3))
    courses = [build_course(seed, 3.2) for seed in range(3)]
    scores, _ = score_brains(brains, courses)

    for number in (0, 7, 19):
        # Fly the same brain alone, one course after the other, and calculate the average by hand.
        metres = [record(BrainPilot(brains[[number]]), course)[0]["results"][0]["metres"] for course in courses]
        assert scores[number] == pytest.approx(np.mean(metres) / 8, abs=0.01)


def test_the_drone_that_got_furthest_is_ranked_first():
    header, _ = record(BrainPilot(random_brains(50, np.random.default_rng(4))), build_course(1, 3.2), count=50)
    metres = [result["metres"] for result in header["results"]]
    assert metres[header["watched"][0]["number"]] == max(metres)
