"""Notices when a drone touches something. For this, a drone is a ball."""

import numpy as np

from storm_pilot.world.corridor import HEIGHT, WIDTH
from storm_pilot.world.drone import RADIUS

NOTHING, OBSTACLE, WALL, FLOOR, CEILING = range(5)
NAMES = ["nothing", "obstacle", "wall", "floor", "ceiling"]


def what_it_touches(position: np.ndarray, boxes: np.ndarray) -> np.ndarray:
    """One of the numbers above for every drone. boxes are the ones near each drone."""
    x, y, z = position[:, 0], position[:, 1], position[:, 2]
    touched = np.zeros(len(position), np.int8)
    touched[z > HEIGHT - RADIUS] = CEILING
    touched[z < RADIUS] = FLOOR
    touched[(np.abs(y) > WIDTH / 2 - RADIUS) | (x < RADIUS)] = WALL  # the corridor is closed behind the start
    touched[_touches_a_box(position, boxes)] = OBSTACLE
    return touched


def _touches_a_box(position, boxes):
    away = position[:, None] - closest_point(position, boxes)
    distance_squared = (away * away).sum(axis=2)
    return (distance_squared < RADIUS * RADIUS).any(axis=1)


def closest_point(position: np.ndarray, boxes: np.ndarray) -> np.ndarray:
    """The point of every box that is closest to the drone. Sorted as [drone, box, number]."""
    return np.clip(position[:, None], boxes[..., :3], boxes[..., 3:])
