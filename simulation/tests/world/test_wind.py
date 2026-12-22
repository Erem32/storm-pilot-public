import numpy as np
import pytest

from storm_pilot.world.course import build_course
from storm_pilot.world.drone import AIR_DRAG, drones_at_start, move
from storm_pilot.world.rotation import UP
from storm_pilot.world.wind import Winds

HOVER = np.full((1, 1), 9.81, np.float32)


def wind_of(seed, strength, seconds=0.0, x=0.0):
    winds = Winds([build_course(seed, 2.5, wind=strength)])
    return winds.at(seconds, np.zeros(1, int), np.full(1, x, np.float32))[0]


def test_the_same_seed_gives_the_same_wind():
    assert np.array_equal(wind_of(3, 10, seconds=4, x=20), wind_of(3, 10, seconds=4, x=20))
    assert not np.array_equal(wind_of(3, 10), wind_of(4, 10))


def test_wind_doesnt_change_the_obstacles():
    assert np.array_equal(build_course(3, 2.5).boxes, build_course(3, 2.5, wind=10).boxes)


def test_it_is_as_strong_as_it_should_be_on_average_and_comes_from_all_sides():
    winds = Winds([build_course(seed, 2.5, wind=10) for seed in range(200)])
    course_of, x = np.arange(200), np.linspace(0, 80, 200)
    blowing = np.concatenate([winds.at(seconds, course_of, x) for seconds in np.arange(0, 40, 0.5)])
    speed = np.hypot(blowing[:, 0], blowing[:, 1])
    assert speed.mean() == pytest.approx(10, rel=0.1)
    assert speed.max() < 21
    assert np.abs(blowing.mean(axis=0)).max() < 1  # no favourite direction


def test_a_gust_reaches_the_front_before_the_back():
    """At every moment, the wind is different along the corridor."""
    assert not np.allclose(wind_of(3, 10, x=0), wind_of(3, 10, x=15), atol=0.5)


def test_a_hovering_drone_drifts_with_the_wind():
    drones, wind = drones_at_start(1), np.array([[0, 6, 0]], np.float32)
    for _ in range(60):
        move(drones, HOVER, UP[None], wind)
    assert drones.position[0, 1] > 0.5
    assert drones.position[0, 0] == pytest.approx(2)
    # In the first second, the speed is about drag times wind.
    assert drones.velocity[0, 1] == pytest.approx(6 * (1 - np.exp(-AIR_DRAG)), rel=0.02)
