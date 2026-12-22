"""The state of the drones. Every array has one row per drone, so 1 and 500 drones use the same code."""

from dataclasses import dataclass

import numpy as np

from storm_pilot.world import corridor

START = (2.0, 0.0, corridor.HEIGHT / 2)  # 2 m into the corridor, in the middle


@dataclass
class Drones:
    position: np.ndarray  # metres: forward, left, up
    rotation: np.ndarray  # a quaternion: w, x, y, z. Level is 1, 0, 0, 0


def drones_at_start(count: int) -> Drones:
    return Drones(
        position=np.tile(np.array(START, np.float32), (count, 1)),
        rotation=np.tile(np.array([1, 0, 0, 0], np.float32), (count, 1)),
    )
