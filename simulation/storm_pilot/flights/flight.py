"""The heart of the program: many drones in the air at the same time.

One call of next_moment is 1/15 of a second: every pilot decides once, then the world moves four small steps.
Training and recorded flights both use this class, so what you watch is what was trained.
"""

import numpy as np

from storm_pilot.senses.inputs import all_inputs
from storm_pilot.senses.lasers import NORMAL, Sight, look
from storm_pilot.world.autopilot import steer
from storm_pilot.world.course import FINISH, Course, boxes_near
from storm_pilot.world.crash import NOTHING, what_it_touches
from storm_pilot.world.drone import START, STEPS_PER_SECOND, drones_at_start, move
from storm_pilot.world.wind import Winds

MOMENTS_PER_SECOND = 15
STEPS_PER_MOMENT = STEPS_PER_SECOND // MOMENTS_PER_SECOND
TIME_LIMIT = 40 * MOMENTS_PER_SECOND  # moments

FLYING, FINISHED, CRASHED, STUCK, TOO_SLOW = range(5)
ENDINGS = ["flying", "finished", "crashed", "stuck", "too slow"]
STUCK_AFTER = 2 * MOMENTS_PER_SECOND  # moments without getting any further
SMALLEST_PROGRESS = 0.4  # metres that count as getting further


class Flight:
    def __init__(
        self,
        pilot,
        courses: list[Course],
        course_of: np.ndarray,
        sight: Sight = NORMAL,
        start_at: np.ndarray | None = None,
    ):
        """course_of says for every drone which of the courses it flies. Normally, all start at the same place."""
        count = len(course_of)
        self.pilot = pilot
        self.sight = sight
        self.boxes = np.stack([course.boxes for course in courses])
        self.winds = Winds(courses)
        self.moment = 0

        # Only drones that are still flying. All of these arrays get shorter when drones crash.
        self.drones = drones_at_start(count)
        if start_at is not None:
            self.drones.position = start_at
        self.numbers = np.arange(count)  # who is in which row
        self.course_of = course_of
        self.checkpoint = np.full(count, START[0], np.float32)
        self.checkpoint_moment = np.zeros(count, int)
        self.air_push = np.zeros((count, 3), np.float32)  # on average during the last moment

        # The results of all drones. These arrays keep their length.
        self.furthest = np.full(count, START[0], np.float32)  # metres
        self.ending = np.zeros(count, np.int8)
        self.ended_at = np.zeros(count, int)  # moment
        self.touched = np.zeros(count, np.int8)
        self.end_position = self.drones.position.copy()

    def next_moment(self) -> None:
        near = boxes_near(self.boxes, self.course_of, self.drones.position[:, 0])
        self.lasers = look(self.drones.position, near, self.sight)
        feeling = self.air_push if self.sight.feels_air else None
        self.wish = self.pilot(all_inputs(self.drones, self.lasers, feeling), self.numbers)
        wind = self.winds.at(self.moment / MOMENTS_PER_SECOND, self.course_of, self.drones.position[:, 0])
        self.moment += 1
        self.air_push = np.zeros_like(self.air_push)
        for _ in range(STEPS_PER_MOMENT):
            power, top = steer(self.wish, self.drones.velocity)
            self.air_push += move(self.drones, power, top, wind) / STEPS_PER_MOMENT
            touched = what_it_touches(self.drones.position, near)
            self._end(touched != NOTHING, CRASHED, touched)
            self._end(self.drones.position[:, 0] >= FINISH, FINISHED)
        self._check_progress()

    def remove_ended(self) -> None:
        """Forgets the drones that are out, so nothing is calculated for them any more."""
        flying = self.ending[self.numbers] == FLYING
        if flying.all():
            return
        self.drones = self.drones.pick(flying)
        self.numbers = self.numbers[flying]
        self.course_of = self.course_of[flying]
        self.checkpoint = self.checkpoint[flying]
        self.checkpoint_moment = self.checkpoint_moment[flying]
        self.air_push = self.air_push[flying]

    def ranking(self) -> np.ndarray:
        """The numbers of all drones, the best first. Further is better, and at the same distance faster is better."""
        return np.lexsort([self.ended_at, -self.furthest])

    def _end(self, rows: np.ndarray, ending: int, touched: np.ndarray | None = None) -> None:
        """Writes down how the flight ended, but only the first time something happens to a drone."""
        if not rows.any():
            return
        rows = rows & (self.ending[self.numbers] == FLYING)
        numbers = self.numbers[rows]
        self.ending[numbers] = ending
        self.ended_at[numbers] = self.moment
        self.end_position[numbers] = self.drones.position[rows]
        self._note_furthest(numbers, self.drones.position[rows, 0])
        if touched is not None:
            self.touched[numbers] = touched[rows]

    def _note_furthest(self, numbers: np.ndarray, x: np.ndarray) -> None:
        # Everybody who finished got equally far, so a drone gains nothing by crossing the line faster.
        self.furthest[numbers] = np.minimum(np.maximum(self.furthest[numbers], x), FINISH)

    def _check_progress(self) -> None:
        x = self.drones.position[:, 0]
        flying = self.ending[self.numbers] == FLYING
        numbers = self.numbers[flying]
        self._note_furthest(numbers, x[flying])

        further = x > self.checkpoint + SMALLEST_PROGRESS
        self.checkpoint = np.where(further, x, self.checkpoint)
        self.checkpoint_moment = np.where(further, self.moment, self.checkpoint_moment)
        self._end(self.moment - self.checkpoint_moment >= STUCK_AFTER, STUCK)
        if self.moment >= TIME_LIMIT:
            self._end(np.ones(len(self.numbers), bool), TOO_SLOW)
