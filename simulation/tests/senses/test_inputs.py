import numpy as np
import pytest

from storm_pilot.senses.inputs import INPUTS, all_inputs, for_people
from storm_pilot.senses.lasers import RANGE
from storm_pilot.world.autopilot import steer
from storm_pilot.world.drone import drones_at_start, move

FREE = np.full((1, 17), RANGE, np.float32)


def flying_forward():
    drones = drones_at_start(1)
    for _ in range(15):
        move(drones, *steer(np.array([[4, 0, 0]], np.float32), drones.velocity))
    return drones


def test_a_drone_at_the_start_sees_free_space_and_feels_nothing():
    inputs = all_inputs(drones_at_start(1), FREE)[0]
    assert len(inputs) == INPUTS == 25
    assert inputs == pytest.approx([1] * 17 + [0, 0, 0] + [0, 0] + [0, 0, 1])


def test_leaning_forward_can_be_felt():
    drones = flying_forward()
    assert all_inputs(drones, FREE)[0, 17] > 0, "it moves forward"
    assert all_inputs(drones, FREE)[0, 22] < -0.2, "up is now behind it"
    assert for_people(drones)[0, 3] > 20, "degrees"
