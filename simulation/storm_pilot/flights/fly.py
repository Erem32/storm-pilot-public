"""Flies one course and returns what the viewer needs to draw it."""

import numpy as np

from storm_pilot.pilots.straight import motors_off, straight_ahead
from storm_pilot.world import corridor
from storm_pilot.world.autopilot import steer
from storm_pilot.world.drone import STEPS_PER_SECOND, drones_at_start, move, stop_at_floor
from storm_pilot.world.rotation import UP

MOMENTS_PER_SECOND = 15  # how often a pilot decides, and how often the drones are saved
STEPS_PER_MOMENT = STEPS_PER_SECOND // MOMENTS_PER_SECOND

PILOTS = {"straight": straight_ahead, "off": motors_off}


def fly(pilot_name: str, seconds: float = 20) -> tuple[dict, dict]:
    pilot = PILOTS[pilot_name]
    drones = drones_at_start(1)
    positions, rotations = [drones.position], [drones.rotation]

    for _ in range(round(seconds * MOMENTS_PER_SECOND)):
        wish = pilot(count=1)
        for _ in range(STEPS_PER_MOMENT):
            if wish is None:
                power, top = np.zeros((1, 1), np.float32), UP[None]
            else:
                power, top = steer(wish, drones.velocity)
            move(drones, power, top)
            stop_at_floor(drones)
        positions.append(drones.position.copy())
        rotations.append(drones.rotation.copy())

    header = {
        "pilot": pilot_name,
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
