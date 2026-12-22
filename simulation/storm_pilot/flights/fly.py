"""Flies one course and returns what the viewer needs to draw it."""

from storm_pilot.world import corridor
from storm_pilot.world.drone import drones_at_start


def fly() -> tuple[dict, dict]:
    drones = drones_at_start(1)
    header = {
        "corridor": {
            "length": corridor.LENGTH,
            "width": corridor.WIDTH,
            "height": corridor.HEIGHT,
            "room_length": corridor.ROOM_LENGTH,
        }
    }
    # Both arrays are sorted as [moment, drone, number]. There is only one moment so far.
    return header, {"position": drones.position[None], "rotation": drones.rotation[None]}
