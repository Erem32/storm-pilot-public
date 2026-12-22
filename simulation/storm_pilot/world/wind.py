"""The wind. Its direction turns slowly, and gusts roll through the corridor, so drones at different places feel them at
different moments. Every course has its own wind, and the same seed always gives the same one.

It is a test for the pilots, not a model of real air: the wind blows straight through walls and obstacles.
"""

import numpy as np

from storm_pilot.world.course import Course

BREEZE, STORM = 5.0, 10.0  # metres per second on average. Gusts are up to twice as strong
FULL_TURN = 2 * np.pi


class Winds:
    def __init__(self, courses: list[Course]):
        self.strength = np.array([course.wind for course in courses], np.float32)
        numbers = np.array([_random_numbers(course.seed) for course in courses], np.float32)
        self.first_angle, self.turning, self.lifting, self.gust, self.shape = np.split(numbers, [1, 4, 6, 9], axis=1)

    def at(self, seconds: float, course_of: np.ndarray, x: np.ndarray) -> np.ndarray:
        """The wind for every drone, in metres per second: forward, left, up. x is how far along the corridor it is."""
        if not self.strength.any():
            return np.zeros((len(x), 3), np.float32)
        far, period, start = self.turning[course_of].T
        angle = self.first_angle[course_of, 0] + far * np.sin(FULL_TURN * seconds / period + start)
        lift_period, lift_start = self.lifting[course_of].T
        up = 0.35 * np.sin(FULL_TURN * seconds / lift_period + lift_start)

        gust_period, gust_length, gust_start = self.gust[course_of].T
        wave = np.sin(FULL_TURN * (seconds / gust_period - x / gust_length) + gust_start)
        second_wave = np.sin(FULL_TURN * (seconds / 2.3 - x / 17) + self.shape[course_of, 0])
        speed = self.strength[course_of] * (1 + 0.6 * wave + 0.4 * second_wave)
        return (speed * np.stack([np.cos(angle), np.sin(angle), up])).T.astype(np.float32)


def _random_numbers(seed: int) -> list[float]:
    """The course uses the seed itself. The 1 behind it gives the wind random numbers of its own."""
    random = np.random.default_rng([seed, 1])
    return [
        random.uniform(0, FULL_TURN),  # the first direction: any
        *(random.uniform(0.4, 1.2), random.uniform(9, 18), random.uniform(0, FULL_TURN)),  # how it turns
        *(random.uniform(5, 11), random.uniform(0, FULL_TURN)),  # up and down
        *(random.uniform(4, 7), random.uniform(25, 45), random.uniform(0, FULL_TURN)),  # long gusts
        random.uniform(0, FULL_TURN),  # short gusts
    ]
