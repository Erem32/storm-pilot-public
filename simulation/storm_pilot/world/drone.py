"""How drones move. Every array has one row per drone, so 1 and 500 drones use the same code."""

from dataclasses import dataclass

import numpy as np

from storm_pilot.world import corridor

STEPS_PER_SECOND = 60
TIME_STEP = 1 / STEPS_PER_SECOND  # seconds
GRAVITY = np.array([0, 0, -9.81], np.float32)  # metres per second, every second
RADIUS = 0.2  # metres. For crashes, a drone is a ball of this size
START = (2.0, 0.0, corridor.HEIGHT / 2)  # 2 m into the corridor, in the middle


@dataclass
class Drones:
    position: np.ndarray  # metres: forward, left, up
    velocity: np.ndarray  # metres per second: forward, left, up
    rotation: np.ndarray  # a quaternion: w, x, y, z. Level is 1, 0, 0, 0


def drones_at_start(count: int) -> Drones:
    return Drones(
        position=np.tile(np.array(START, np.float32), (count, 1)),
        velocity=np.zeros((count, 3), np.float32),
        rotation=np.tile(np.array([1, 0, 0, 0], np.float32), (count, 1)),
    )


def move(drones: Drones) -> None:
    """Moves all drones one time step into the future."""
    drones.velocity = drones.velocity + GRAVITY * TIME_STEP
    drones.position = drones.position + drones.velocity * TIME_STEP


def stop_at_floor(drones: Drones) -> None:
    landed = drones.position[:, 2] < RADIUS
    drones.position[landed, 2] = RADIUS
    drones.velocity[landed] = 0
