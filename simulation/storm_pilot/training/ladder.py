"""The difficulty ladder: wide gaps first, and tighter ones when the drones are ready."""

import numpy as np

from storm_pilot.flights.measure import TRAINING
from storm_pilot.world.course import WIDEST_GAP, Course, build_course

READY = 0.6  # the best 40 drones must finish this part of their courses
STEP = 0.07  # metres


class Ladder:
    def __init__(self, tightest: float):
        self.tightest = tightest
        self.gap = WIDEST_GAP

    def next_courses(self, count: int, random: np.random.Generator) -> list[Course]:
        """Half of the courses are as hard as possible. The others are easier, because drones forget what they don't practise."""
        gaps = np.full(count, self.gap)
        gaps[count // 2 :] = random.uniform(self.gap, WIDEST_GAP, size=count - count // 2)
        return [build_course(TRAINING + int(random.integers(900_000)), float(gap)) for gap in gaps]

    def climb(self, finished: float) -> None:
        if finished > READY:
            self.gap = max(self.tightest, self.gap - STEP)
