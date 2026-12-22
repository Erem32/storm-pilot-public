"""Flies one course and returns what the viewer needs to draw it."""

import numpy as np

from storm_pilot.world import corridor
from storm_pilot.world.drone import STEPS_PER_SECOND, drones_at_start, move, stop_at_floor

MOMENTS_PER_SECOND = 15  # how often the drones are saved
STEPS_PER_MOMENT = STEPS_PER_SECOND // MOMENTS_PER_SECOND


def fly(seconds: float = 2) -> tuple[dict, dict]:
    drones = drones_at_start(1)
    positions, rotations = [drones.position], [drones.rotation]

    for _ in range(round(seconds * MOMENTS_PER_SECOND)):
        for _ in range(STEPS_PER_MOMENT):
            move(drones)
            stop_at_floor(drones)
        positions.append(drones.position.copy())
        rotations.append(drones.rotation.copy())

    header = {
        "moments_per_second": MOMENTS_PER_SECOND,
        "corridor": {
            "length": corridor.LENGTH,
            "width": corridor.WIDTH,
            "height": corridor.HEIGHT,
            "room_length": corridor.ROOM_LENGTH,
        },
    }
    # Both arrays are sorted as [moment, drone, number].
    return header, {"position": np.stack(positions), "rotation": np.stack(rotations)}
