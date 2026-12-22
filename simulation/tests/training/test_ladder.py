import numpy as np
import pytest

from storm_pilot.training.ladder import Ladder
from storm_pilot.world.course import WIDEST_GAP


def test_it_only_gets_harder_when_the_drones_are_ready():
    ladder = Ladder(tightest=1.8)
    ladder.climb(finished=0.5)
    assert ladder.gap == WIDEST_GAP
    ladder.climb(finished=0.7)
    assert ladder.gap < WIDEST_GAP


def test_it_stops_at_the_tightest_gap():
    ladder = Ladder(tightest=1.8)
    for _ in range(100):
        ladder.climb(finished=1.0)
    assert ladder.gap == pytest.approx(1.8)


def test_easy_courses_stay_in_the_mix():
    ladder = Ladder(tightest=1.8)
    ladder.gap = 1.8
    gaps = [course.gap for course in ladder.next_courses(6, np.random.default_rng(0))]
    assert gaps[:3] == [1.8] * 3
    assert all(1.8 <= gap <= WIDEST_GAP for gap in gaps) and max(gaps) > 2.2
