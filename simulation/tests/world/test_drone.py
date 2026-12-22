import numpy as np
import pytest

from storm_pilot.world.drone import RADIUS, drones_at_start, move, stop_at_floor


def drop(steps, start_height=100.0):
    drones = drones_at_start(1)
    drones.position[0, 2] = start_height
    for _ in range(steps):
        move(drones)
    return drones


def test_gravity_makes_it_faster_and_only_downwards():
    assert drop(steps=60).velocity[0] == pytest.approx([0, 0, -9.81], abs=1e-4)


def test_it_falls_as_far_as_the_school_formula_says():
    fallen = 100 - drop(steps=60).position[0, 2]
    # We move in small jumps, so we are a little off: less than 10 centimetres after one second.
    assert fallen == pytest.approx(0.5 * 9.81 * 1**2, abs=0.1)


def test_it_stops_on_the_floor():
    drones = drop(steps=60, start_height=2.0)
    stop_at_floor(drones)
    assert drones.position[0, 2] == pytest.approx(RADIUS)
    assert np.all(drones.velocity == 0)
