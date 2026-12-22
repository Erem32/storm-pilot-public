"""Builds random obstacle courses. The same seed and gap always give exactly the same course.

Every obstacle is made of boxes. A box is six numbers: its lowest x, y, z and its highest x, y, z.
"""

from dataclasses import dataclass

import numpy as np

from storm_pilot.world.corridor import HEIGHT, LENGTH, ROOM_LENGTH, ROOMS, WIDTH

WIDEST_GAP = 3.6  # metres, the easiest course
TIGHTEST_GAP = 1.8  # metres, the hardest course

SIDE = WIDTH / 2  # the walls are at y = -SIDE and y = SIDE
BOXES_PER_ROOM = 4
NO_BOX = [-99, -99, -99, -98, -98, -98]  # fills unused places, far away from everything


@dataclass
class Course:
    seed: int
    gap: float
    boxes: np.ndarray  # sorted as [room, box, number]
    obstacles: list[str]  # one name per room, "" for the empty first room
    wind: float = 0  # metres per second on average. wind.py calculates it


def build_course(seed: int, gap: float, wind: float = 0) -> Course:
    random = np.random.default_rng(seed)
    boxes = np.full((ROOMS, BOXES_PER_ROOM, 6), NO_BOX, np.float32)
    names = [""]
    for room in range(1, ROOMS):
        x = room * ROOM_LENGTH + random.uniform(3, 5)
        name, build = OBSTACLES[random.integers(len(OBSTACLES))]
        inside = [box for box in map(_cut_at_walls, build(x, gap, random)) if box[1] < box[4]]
        boxes[room, : len(inside)] = inside
        names.append(name)
    return Course(seed, gap, boxes, names, wind)


def _window(x, gap, random):
    """A wall with a square hole: one box on each side of the hole, one below it and one above it."""
    right, bottom = random.uniform(-SIDE, SIDE - gap), random.uniform(0, HEIGHT - gap)
    left, top, back = right + gap, bottom + gap, x + 0.4
    return [
        [x, -SIDE, 0, back, right, HEIGHT],
        [x, left, 0, back, SIDE, HEIGHT],
        [x, right, 0, back, left, bottom],
        [x, right, top, back, left, HEIGHT],
    ]


def _pillars(x, gap, random):
    """Three pillars from the floor to the ceiling. The middle one stands a little further back."""
    thick = 0.5
    first = random.uniform(-SIDE, -SIDE + gap)
    boxes = []
    for number, shift in enumerate([0, 1.2, 0]):
        y = first + number * (gap + thick)
        boxes.append([x + shift, y, 0, x + shift + thick, y + thick, HEIGHT])
    return boxes


def _bar(x, gap, random):
    """A low wall to fly over, or a high one to fly under. The opening is a bit lower than in the other obstacles."""
    opening = gap * 0.75
    if random.random() < 0.5:
        return [[x, -SIDE, 0, x + 0.6, SIDE, HEIGHT - opening]]
    return [[x, -SIDE, opening, x + 0.6, SIDE, HEIGHT]]


def _half_wall(x, gap, random):
    """A wall with an opening on the left or on the right."""
    if random.random() < 0.5:
        return [[x, -SIDE, 0, x + 0.6, SIDE - gap, HEIGHT]]
    return [[x, -SIDE + gap, 0, x + 0.6, SIDE, HEIGHT]]


OBSTACLES = [("window wall", _window), ("pillars", _pillars), ("bar", _bar), ("half wall", _half_wall)]


def _cut_at_walls(box):
    x1, y1, z1, x2, y2, z2 = box
    return [x1, max(y1, -SIDE), z1, x2, min(y2, SIDE), z2]


def boxes_near(boxes: np.ndarray, course_of: np.ndarray, x: np.ndarray) -> np.ndarray:
    """The boxes each drone could touch or see: those in its own room and in the next one.

    boxes holds many courses: [course, room, box, number]. course_of says which course each drone flies.
    """
    room = np.clip((x / ROOM_LENGTH).astype(int), 0, ROOMS - 1)
    next_room = np.minimum(room + 1, ROOMS - 1)
    return np.concatenate([boxes[course_of, room], boxes[course_of, next_room]], axis=1)


FINISH = LENGTH
