import numpy as np
import pytest

from storm_pilot.world.autopilot import steer
from storm_pilot.world.drone import RADIUS, drones_at_start, move, stop_at_floor
from storm_pilot.world.rotation import UP, rotate

MOTORS_OFF = np.zeros((1, 1), np.float32)


def drop(steps, start_height=100.0):
    drones = drones_at_start(1)
    drones.position[0, 2] = start_height
    for _ in range(steps):
        move(drones, MOTORS_OFF, UP[None])
    return drones


def fly_with_wish(wish, seconds):
    """Returns the drones after every step."""
    drones = drones_at_start(1)
    history = []
    for _ in range(round(seconds * 60)):
        move(drones, *steer(np.array([wish], np.float32), drones.velocity))
        history.append((drones.velocity[0].copy(), rotate(drones.rotation, UP[None])[0]))
    return drones, history


def test_it_falls_almost_as_far_as_the_school_formula_says():
    fallen = 100 - drop(steps=60).position[0, 2]
    # The formula ignores air, and the air slows our drone down. After one second that is about half a metre.
    formula = 0.5 * 9.81 * 1**2
    assert formula - 0.6 < fallen < formula


def test_it_stops_on_the_floor():
    drones = drop(steps=60, start_height=2.0)
    stop_at_floor(drones)
    assert drones.position[0, 2] == pytest.approx(RADIUS)
    assert np.all(drones.velocity == 0)


def test_it_hovers_when_the_wish_is_zero():
    drones, _ = fly_with_wish([0, 0, 0], seconds=5)
    assert drones.position[0] == pytest.approx([2, 0, 2], abs=0.01)


def test_it_leans_before_it_gets_fast():
    _, history = fly_with_wish([4, 0, 0], seconds=5)
    velocity, top = history[14]  # after a quarter of a second
    assert top[0] > 0.2, "it should lean forward already"
    assert velocity[0] < 1, "it should still be slow"


@pytest.mark.parametrize("wish", [[4, 0, 0], [0, 3, 0], [0, -3, 0], [2, 1, 1]])
def test_it_reaches_about_the_speed_it_wants(wish):
    drones, _ = fly_with_wish(wish, seconds=5)
    assert drones.velocity[0] == pytest.approx(wish, abs=0.7)
