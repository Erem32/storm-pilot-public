"""The difficulty ladder: wide gaps and calm air first. When the drones are ready, the gaps shrink and the wind grows."""

import numpy as np

from storm_pilot.flights.measure import TRAINING
from storm_pilot.world.course import WIDEST_GAP, Course, build_course

READY = 0.6  # the best 40 drones must finish this part of their courses
STEP = 0.07  # metres


class Ladder:
    def __init__(self, tightest: float, strongest_wind: float = 0):
        self.tightest = tightest
        self.strongest_wind = strongest_wind
        self.gap = WIDEST_GAP

    @property
    def wind(self) -> float:
        """Metres per second. Both get harder together: the wind is strongest when the gaps are tightest."""
        if not self.strongest_wind:
            return 0
        return self.strongest_wind * (WIDEST_GAP - self.gap) / (WIDEST_GAP - self.tightest)

    def next_courses(self, count: int, random: np.random.Generator) -> list[Course]:
        """Half of the courses are as hard as possible. The others are easier, because drones forget what they don't practise."""
        gaps = np.full(count, self.gap)
        gaps[count // 2 :] = random.uniform(self.gap, WIDEST_GAP, size=count - count // 2)
        winds = np.full(count, self.wind)
        if self.strongest_wind:
            winds[count // 2 :] = random.uniform(0, self.wind, size=count - count // 2)
        return [
            build_course(TRAINING + int(random.integers(900_000)), float(gap), float(wind))
            for gap, wind in zip(gaps, winds)
        ]

    def climb(self, finished: float) -> None:
        if finished > READY:
            self.gap = max(self.tightest, self.gap - STEP)
