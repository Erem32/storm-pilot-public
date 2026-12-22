"""Everything a drone knows: 25 numbers with normal eyes. The hand-written pilot and the AI get exactly the same ones.

It is NOT told the map, the kind of obstacle, where the gap is or how the wind blows. The champion feels how hard the air
pushes it, as real drones can: their motion sensor measures every push, and the part that the motors didn't do is the air.
"""

import numpy as np

from storm_pilot.senses.lasers import NORMAL, RANGE, Sight
from storm_pilot.world.corridor import HEIGHT, WIDTH
from storm_pilot.world.drone import Drones
from storm_pilot.world.rotation import UP, rotate, rotate_back

LASERS = len(NORMAL.directions)
FEELINGS = 3 + 2 + 3  # speed, distance to the middle, which way is up
INPUTS = LASERS + FEELINGS
USUAL_SPEED = 5.0  # metres per second
USUAL_AIR_PUSH = 3.0  # metres per second, every second


def inputs_of(sight: Sight) -> int:
    """How many numbers a drone with these eyes gets."""
    return len(sight.directions) + FEELINGS + (3 if sight.feels_air else 0)


def all_inputs(drones: Drones, lasers: np.ndarray, air_push: np.ndarray | None = None) -> np.ndarray:
    """One row of numbers per drone. All are scaled to roughly -1 to 1, so no input drowns out the others."""
    middle = np.array([0, HEIGHT / 2], np.float32)
    which_way_is_up = rotate_back(drones.rotation, np.broadcast_to(UP, drones.position.shape))
    inputs = np.concatenate(
        [
            lasers / RANGE,  # 17 numbers with normal eyes: 0 is touching, 1 is free
            drones.velocity / USUAL_SPEED,  # 3 numbers: forward, left, up
            (middle - drones.position[:, 1:]) / (WIDTH / 2),  # 2 numbers: how far to the middle, sideways and in height
            which_way_is_up,  # 3 numbers: 0, 0, 1 means level
        ],
        axis=1,
    )
    if air_push is None:
        return inputs
    return np.concatenate([inputs, air_push / USUAL_AIR_PUSH], axis=1)  # 3 numbers: forward, left, up


def split_inputs(inputs: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """The way back, for pilots that want metres: lasers, velocity, distance to the middle, which way is up."""
    lasers, velocity, middle, up = np.split(inputs, [-FEELINGS, -FEELINGS + 3, -FEELINGS + 5], axis=1)
    return lasers * RANGE, velocity * USUAL_SPEED, middle * (WIDTH / 2), up


def for_people(drones: Drones) -> np.ndarray:
    """What it feels, in units people know: speed forward, left and up in m/s, lean in degrees, metres left, height."""
    top = rotate(drones.rotation, np.broadcast_to(UP, drones.position.shape))
    lean = np.degrees(np.arccos(np.clip(top[:, 2:], -1, 1)))
    return np.concatenate([drones.velocity, lean, drones.position[:, 1:]], axis=1)
