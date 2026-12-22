import numpy as np
import pytest

from storm_pilot.world.rotation import UP, rotate, rotate_back, turn

LEVEL = np.array([[1, 0, 0, 0]], np.float32)


def turned_by(degrees, axis):
    """Turns a level drone in 1000 small steps."""
    rotation = LEVEL
    spin = np.array([axis], np.float32) * np.radians(degrees)
    for _ in range(1000):
        rotation = turn(rotation, spin, 1 / 1000)
    return rotation


def test_a_quarter_turn_to_the_front_makes_the_top_point_forward():
    rotation = turned_by(90, axis=[0, 1, 0])
    assert rotate(rotation, UP[None])[0] == pytest.approx([1, 0, 0], abs=1e-3)


def test_rotating_back_undoes_the_rotation():
    rotation = turned_by(70, axis=[0.6, 0, 0.8])
    direction = np.array([[1, 2, 3]], np.float32)
    assert rotate_back(rotation, rotate(rotation, direction))[0] == pytest.approx(direction[0], abs=1e-3)
