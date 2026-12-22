"""What happens to a drone after its crash: the motors are off and it tumbles to the floor.

This doesn't matter for learning. It is only calculated for flights that somebody will watch.
"""

import numpy as np

from storm_pilot.world.corridor import HEIGHT, WIDTH
from storm_pilot.world.crash import closest_point
from storm_pilot.world.drone import GRAVITY, TIME_STEP, Drones, lean_towards
from storm_pilot.world.rotation import UP, cross, rotate_back, turn

SIZE = 0.15  # metres it keeps away from walls
FLAT = 0.05  # metres between its middle and the floor when it lies there
BOUNCE = 0.3  # part of the speed that is left after hitting something


def start_tumbling(drones: Drones) -> None:
    """The faster the crash, the faster it spins. A drone that flew forward flips over to the front."""
    drones.spin = 3 * rotate_back(drones.rotation, cross(UP, drones.velocity))


def fall(drones: Drones, boxes: np.ndarray) -> None:
    """One time step. boxes are the ones near each wreck."""
    drones.velocity = drones.velocity + GRAVITY * np.float32(TIME_STEP)
    drones.position = drones.position + drones.velocity * np.float32(TIME_STEP)
    drones.rotation = turn(drones.rotation, drones.spin, TIME_STEP)

    for box in range(boxes.shape[1]):
        away = drones.position - closest_point(drones.position, boxes[:, box : box + 1])[:, 0]
        _push_out(drones, away)
    _stay_between_the_walls(drones)

    lying = drones.position[:, 2] <= FLAT
    drones.position[lying, 2] = FLAT
    if lying.any():
        on_floor = drones.pick(lying)
        lean_towards(on_floor, np.broadcast_to(UP, on_floor.position.shape))  # it flops down flat
        drones.rotation[lying], drones.spin[lying] = on_floor.rotation, on_floor.spin
        drones.velocity[lying] *= [0.8, 0.8, -BOUNCE]


def _push_out(drones, away):
    """Moves wrecks out of a box. away points from the box to the wreck and is shorter than SIZE if it is too close."""
    distance = np.sqrt((away * away).sum(axis=1, keepdims=True))
    direction = np.where(distance > 1e-6, away / np.maximum(distance, 1e-6), np.array([-1, 0, 0], np.float32))
    speed_into_box = np.minimum((drones.velocity * direction).sum(axis=1, keepdims=True), 0)
    inside = distance < SIZE
    drones.position = drones.position + inside * direction * (SIZE - distance)
    drones.velocity = drones.velocity - inside * direction * speed_into_box * (1 + BOUNCE)


def _stay_between_the_walls(drones):
    lowest = np.array([SIZE, -WIDTH / 2 + SIZE, -np.inf], np.float32)
    highest = np.array([np.inf, WIDTH / 2 - SIZE, HEIGHT - FLAT], np.float32)
    outside = (drones.position < lowest) | (drones.position > highest)
    drones.velocity = np.where(outside, -BOUNCE * drones.velocity, drones.velocity)
    drones.position = np.clip(drones.position, lowest, highest)
