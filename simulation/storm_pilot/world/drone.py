"""How drones move. Every array has one row per drone, so 1 and 500 drones use the same code."""

from dataclasses import dataclass

import numpy as np

from storm_pilot.world import corridor
from storm_pilot.world.rotation import UP, cross, rotate, rotate_back, turn

STEPS_PER_SECOND = 60
TIME_STEP = 1 / STEPS_PER_SECOND  # seconds
GRAVITY = np.array([0, 0, -9.81], np.float32)  # metres per second, every second
AIR_DRAG = 0.35  # how much the air slows a drone down, or pushes it when there is wind
NO_WIND = np.zeros((1, 3), np.float32)
RADIUS = 0.2  # metres. For crashes, a drone is a ball of this size
START = (2.0, 0.0, corridor.HEIGHT / 2)  # 2 m into the corridor, in the middle


@dataclass
class Drones:
    position: np.ndarray  # metres: forward, left, up
    velocity: np.ndarray  # metres per second: forward, left, up
    rotation: np.ndarray  # a quaternion: w, x, y, z. Level is 1, 0, 0, 0
    spin: np.ndarray  # how fast it turns around its own three axes

    def pick(self, rows: np.ndarray) -> "Drones":
        """A copy with only some of the drones. rows are row numbers, or one True or False per drone."""
        return Drones(self.position[rows], self.velocity[rows], self.rotation[rows], self.spin[rows])

    def copy(self) -> "Drones":
        return Drones(self.position.copy(), self.velocity.copy(), self.rotation.copy(), self.spin.copy())

    def add(self, more: "Drones") -> None:
        self.position = np.concatenate([self.position, more.position])
        self.velocity = np.concatenate([self.velocity, more.velocity])
        self.rotation = np.concatenate([self.rotation, more.rotation])
        self.spin = np.concatenate([self.spin, more.spin])


def drones_at_start(count: int) -> Drones:
    return Drones(
        position=np.tile(np.array(START, np.float32), (count, 1)),
        velocity=np.zeros((count, 3), np.float32),
        rotation=np.tile(np.array([1, 0, 0, 0], np.float32), (count, 1)),
        spin=np.zeros((count, 3), np.float32),
    )


def spread_out(count: int) -> np.ndarray:
    """Different places for a swarm to start: anywhere in the first room, which is empty. Always the same places."""
    random = np.random.default_rng(count)
    away = 3 * RADIUS  # from the walls, the floor and the ceiling
    return np.column_stack(
        [
            random.uniform(away, corridor.ROOM_LENGTH - away, count),
            random.uniform(-corridor.WIDTH / 2 + away, corridor.WIDTH / 2 - away, count),
            random.uniform(away, corridor.HEIGHT - away, count),
        ]
    ).astype(np.float32)


def move(drones: Drones, power: np.ndarray, top: np.ndarray, wind: np.ndarray = NO_WIND) -> np.ndarray:
    """Moves all drones one time step into the future.

    power is how hard the motors push. top is the direction the drone's top should point to. wind is how fast the air
    around each drone moves. Returns how hard the air pushed.
    """
    lean_towards(drones, top)

    push = rotate(drones.rotation, UP * power)  # the motors always push where the top points
    air_push = -AIR_DRAG * (drones.velocity - wind)  # the air pulls the drone along until both are equally fast
    drones.velocity = drones.velocity + (push + air_push + GRAVITY) * np.float32(TIME_STEP)
    drones.position = drones.position + drones.velocity * np.float32(TIME_STEP)
    return air_push


def lean_towards(drones: Drones, top: np.ndarray) -> None:
    """A drone can't turn at once. It speeds up its turning first, so leaning takes about a quarter of a second."""
    wrong_by = cross(UP, rotate_back(drones.rotation, top))
    drones.spin = drones.spin + np.float32(0.2) * (8 * wrong_by - drones.spin)
    drones.rotation = turn(drones.rotation, drones.spin, TIME_STEP)
