"""The lasers measure how far away things are. They are the eyes of the drone.

Normally, 15 lasers look to the front and the sides, in 3 rows of 5. One looks up and one looks down. They stay level when
the drone leans, like a camera on a stabiliser.
"""

from dataclasses import dataclass

import numpy as np

from storm_pilot.world.corridor import HEIGHT, WIDTH

RANGE = 8.0  # metres. A laser that hits nothing shows this distance

ROWS = [35, 0, -35]  # degrees up and down


def laser_directions(columns: list[float], rows: list[float] = ROWS) -> np.ndarray:
    """One arrow of length 1 per laser: first the rows from top left to bottom right, then up, then down."""
    arrows = []
    for up in np.radians(rows):
        for left in np.radians(columns):
            arrows.append([np.cos(up) * np.cos(left), np.cos(up) * np.sin(left), np.sin(up)])
    arrows += [[0, 0, 1], [0, 0, -1]]
    # An exact 0 would mean dividing by zero below, so it becomes a tiny number.
    directions = np.array(arrows, np.float32)
    directions[np.abs(directions) < 1e-4] = 1e-4
    return directions


@dataclass(frozen=True)
class Sight:
    """What kind of eyes a drone has, and if it can feel how hard the air pushes it."""

    directions: np.ndarray
    blindfolded: bool = False
    feels_air: bool = False


# The columns are degrees to the left (plus) and to the right (minus).
NORMAL = Sight(laser_directions([70, 35, 0, -35, -70]))  # 17 lasers
MORE = Sight(laser_directions([70, 52.5, 35, 17.5, 0, -17.5, -35, -52.5, -70]))  # 29 lasers
BLINDFOLD = Sight(NORMAL.directions, blindfolded=True)  # 17 lasers that always say "nothing there"
# 93 lasers. In the middle they are close together, because of two blind spots that made drones crash:
# - A pillar is only half a metre wide. With 17.5 degrees between two lasers, it fits between them until it's 1.6 m away.
# - Lasers that point 25 degrees up already hit the ceiling 4 m ahead. So an opening in a corner was seen much too late.
CHAMPION = Sight(
    laser_directions([90, 60, 40, 24, 12, 4, 0, -4, -12, -24, -40, -60, -90], rows=[50, 25, 10, 0, -10, -25, -50]),
    feels_air=True,
)
SIGHTS = {"normal": NORMAL, "more": MORE, "blindfold": BLINDFOLD, "champion": CHAMPION}


def look(position: np.ndarray, boxes: np.ndarray, sight: Sight) -> np.ndarray:
    """What the drones see: metres for every laser, sorted as [drone, laser]."""
    if sight.blindfolded:
        return np.full((len(position), len(sight.directions)), RANGE, np.float32)
    return measure(position, boxes, sight.directions)


def measure(position: np.ndarray, boxes: np.ndarray, directions: np.ndarray) -> np.ndarray:
    """The distance in metres for every laser of every drone, sorted as [drone, laser].

    Think of a box as three pairs of parallel walls. For each pair, we calculate at which distance the laser goes in and at
    which it comes out. The laser is inside the box only while it is between all three pairs at once. So it hits the box at
    the LAST "in", if that comes before the FIRST "out".
    """
    per_metre = 1 / directions  # metres along the laser for one metre along each axis
    goes_in = comes_out = corridor = None
    for axis, (low, high) in enumerate([(None, None), (-WIDTH / 2, WIDTH / 2), (0, HEIGHT)]):
        here = position[:, axis, None]
        scale = per_metre[:, axis]
        forward = scale > 0  # which side of the pair does the laser meet first?

        to_low = (boxes[:, :, axis] - here)[:, :, None] * scale
        to_high = (boxes[:, :, axis + 3] - here)[:, :, None] * scale
        first, second = np.where(forward, to_low, to_high), np.where(forward, to_high, to_low)
        goes_in = first if goes_in is None else np.maximum(goes_in, first)
        comes_out = second if comes_out is None else np.minimum(comes_out, second)

        if low is not None:  # we are inside the corridor, so only the way out counts
            wall = (np.where(forward, np.float32(high), np.float32(low)) - here) * scale
            corridor = wall if corridor is None else np.minimum(corridor, wall)

    missed = (goes_in > comes_out) | (goes_in <= 0)
    goes_in[missed] = RANGE
    return np.minimum(np.minimum(goes_in.min(axis=1), corridor), RANGE)
