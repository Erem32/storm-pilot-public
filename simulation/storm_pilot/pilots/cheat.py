"""A pilot that cheats: it knows the whole map and the exact wind. It is not an opponent, it answers one question.

If even this pilot can't get through a course, then no AI can, and more training would be wasted.
"""

import numpy as np

from storm_pilot.flights.flight import MOMENTS_PER_SECOND, Flight
from storm_pilot.pilots.brain import FASTEST
from storm_pilot.world.autopilot import EAGERNESS
from storm_pilot.world.corridor import HEIGHT, LENGTH, WIDTH
from storm_pilot.world.course import Course
from storm_pilot.world.drone import AIR_DRAG, RADIUS

SPEED = 2.5  # metres per second. Slower doesn't make the time limit, and faster is less exact
SLICE = 0.25  # metres between two points of the path, forward
SQUARE = 0.2  # metres between two possible places, sideways and in height
LEFT = np.arange(-WIDTH / 2 + SQUARE, WIDTH / 2, SQUARE)
UP = np.arange(SQUARE, HEIGHT, SQUARE)
FORWARD = np.arange(0, LENGTH + 4, SLICE)
MOVES = [(left, up) for left in range(-2, 3) for up in range(-2, 3)]  # squares, from one slice to the next
REACTION = 0.15  # seconds until a decision has an effect


class Cheat:
    def __init__(self, courses: list[Course]):
        self.paths = np.stack([plan_path(course) for course in courses])

    def fly(self, courses: list[Course]) -> Flight:
        """One drone on each course. The courses may have another wind than the ones it planned for."""
        self.flight = Flight(self, courses, np.arange(len(courses)))
        while len(self.flight.numbers):
            self.flight.next_moment()
            self.flight.remove_ended()
        return self.flight

    def __call__(self, inputs: np.ndarray, numbers: np.ndarray) -> np.ndarray:
        flight, drones = self.flight, self.flight.drones
        x = drones.position[:, 0] + np.maximum(drones.velocity[:, 0], 0) * REACTION
        here, later = self._path_at(x), self._path_at(x + 0.5)
        slope = (later - here) / 0.5

        speed = np.empty_like(drones.velocity)
        speed[:, 0] = SPEED / (1 + np.abs(slope).max(axis=1))  # slower where the path bends
        speed[:, 1:] = slope * np.maximum(drones.velocity[:, :1], 0) + 3 * (here - drones.position[:, 1:])
        wind = flight.winds.at(flight.moment / MOMENTS_PER_SECOND + REACTION, flight.course_of, x)
        against_the_wind = AIR_DRAG * (speed - wind) / EAGERNESS
        return np.clip(speed + against_the_wind, -FASTEST, FASTEST).astype(np.float32)

    def _path_at(self, x: np.ndarray) -> np.ndarray:
        place = np.clip(x / SLICE, 0, len(FORWARD) - 2)
        before = place.astype(int)
        part = (place - before)[:, None]
        paths = self.paths[self.flight.course_of]
        rows = np.arange(len(x))
        return paths[rows, before] * (1 - part) + paths[rows, before + 1] * part


def plan_path(course: Course) -> np.ndarray:
    """The best place for the drone at every slice of the corridor: far from everything, without sudden moves.

    It goes forward slice by slice. For every place it remembers the cheapest way to get there, so at the end it only has to
    follow the cheapest one backwards. This is called dynamic programming.
    """
    costs = [_danger(course, x) for x in FORWARD]
    total, came_by = costs[0], []
    for cost in costs[1:]:
        ways = np.stack([_shift(total, *move) + move[0] ** 2 + move[1] ** 2 for move in MOVES])
        came_by.append(ways.argmin(axis=0))
        total = ways.min(axis=0) + cost

    place = np.unravel_index(total.argmin(), total.shape)
    places = [place]
    for best_move in reversed(came_by):
        left, up = MOVES[best_move[place]]
        place = (place[0] - left, place[1] - up)
        places.append(place)
    path = np.array([(LEFT[left], UP[up]) for left, up in reversed(places)])
    smooth = np.array([1, 2, 3, 2, 1]) / 9
    return np.column_stack([np.convolve(np.pad(path[:, axis], 2, "edge"), smooth, "valid") for axis in (0, 1)])


def _danger(course: Course, x: float) -> np.ndarray:
    """A high number for places close to something, sorted as [left, up]."""
    left, up = np.meshgrid(LEFT, UP, indexing="ij")
    free = np.minimum(WIDTH / 2 - np.abs(left), np.minimum(up, HEIGHT - up))
    for x1, y1, z1, x2, y2, z2 in course.boxes.reshape(-1, 6):
        if x1 - 1.5 < x < x2 + 1.5:
            sides = [np.maximum(np.maximum(low - at, at - high), 0) for low, at, high in ((x1, x, x2), (y1, left, y2), (z1, up, z2))]
            free = np.minimum(free, np.sqrt(sum(side * side for side in sides)))
    free = free - RADIUS
    return np.where(free < 0.02, 1e6, 0.15 / np.maximum(free, 0.02) ** 2)


def _shift(total: np.ndarray, left: int, up: int) -> np.ndarray:
    """What the places cost that lie one move earlier. Outside of the corridor, everything is far too expensive."""
    padded = np.pad(total, 2, constant_values=1e9)
    return padded[2 - left : 2 - left + total.shape[0], 2 - up : 2 - up + total.shape[1]]
