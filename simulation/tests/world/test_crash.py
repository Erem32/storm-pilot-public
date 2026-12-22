import numpy as np
import pytest

from storm_pilot.world.course import NO_BOX
from storm_pilot.world.crash import CEILING, FLOOR, NOTHING, OBSTACLE, WALL, what_it_touches

BOX = [10, -1, 0, 11, 1, 2]


@pytest.mark.parametrize(
    "position, expected",
    [
        ([5, 0, 2], NOTHING),
        ([5, 2.85, 2], WALL),
        ([5, -2.85, 2], WALL),
        ([0.1, 0, 2], WALL),
        ([5, 0, 0.15], FLOOR),
        ([5, 0, 3.85], CEILING),
        ([9.85, 0, 1], OBSTACLE),
        ([9.75, 0, 1], NOTHING),
        ([10.5, 0, 2.15], OBSTACLE),
        ([10.5, 0, 1], OBSTACLE),  # inside the box
        ([9.85, 0, 2.15], NOTHING),  # near the edge, but the ball doesn't reach it
    ],
)
def test_what_a_drone_touches(position, expected):
    boxes = np.array([[BOX, NO_BOX]], np.float32)
    assert what_it_touches(np.array([position], np.float32), boxes)[0] == expected
