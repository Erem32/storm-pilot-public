"""The same world once more, for the graphics card: thousands of drones at once, in PyTorch instead of numpy.

It is a copy of world/, senses/ and flights/flight.py, so it can be wrong in a way that nobody notices. That is why a test
flies the same drones in both, and why every result we publish comes from the normal version.
"""

import numpy as np
import torch

from storm_pilot.flights.flight import MOMENTS_PER_SECOND, SMALLEST_PROGRESS, STEPS_PER_MOMENT, STUCK_AFTER, TIME_LIMIT
from storm_pilot.pilots.brain import FASTEST
from storm_pilot.senses.inputs import USUAL_AIR_PUSH, USUAL_SPEED
from storm_pilot.senses.lasers import RANGE, Sight
from storm_pilot.world.autopilot import EAGERNESS, STEEPEST_LEAN, STRONGEST_PUSH, WEAKEST_PUSH
from storm_pilot.world.corridor import HEIGHT, ROOM_LENGTH, ROOMS, WIDTH
from storm_pilot.world.course import FINISH, Course
from storm_pilot.world.drone import AIR_DRAG, RADIUS, START, TIME_STEP
from storm_pilot.world.wind import FULL_TURN, Winds

FLYING, FINISHED, FAILED = 0, 1, 2


class ManyWorlds:
    def __init__(self, count: int, courses: list[Course], sight: Sight, device: str = "cuda"):
        self.count, self.device, self.sight = count, device, sight
        self.directions = self._send(sight.directions)
        self.per_metre = 1 / self.directions
        self.fastest = self._send(FASTEST)
        self.load_courses(courses)
        self.position = torch.zeros(count, 3, device=device)
        self.velocity = torch.zeros(count, 3, device=device)
        self.rotation = torch.zeros(count, 4, device=device)
        self.spin = torch.zeros(count, 3, device=device)
        self.air_push = torch.zeros(count, 3, device=device)
        self.moment = torch.zeros(count, device=device)
        self.furthest = torch.zeros(count, device=device)
        self.checkpoint = torch.zeros(count, device=device)
        self.checkpoint_moment = torch.zeros(count, device=device)
        self.course_of = torch.zeros(count, dtype=torch.long, device=device)
        self.start_again(torch.ones(count, dtype=torch.bool, device=device))

    def load_courses(self, courses: list[Course]) -> None:
        """likely says how often each course is chosen. The ladder changes it."""
        winds = Winds(courses)
        self.boxes = self._send(np.stack([course.boxes for course in courses]))
        self.likely = torch.ones(len(courses), device=self.device)
        self.wind_numbers = self._send(
            np.column_stack([winds.strength, winds.first_angle, winds.turning, winds.lifting, winds.gust, winds.shape])
        )

    def start_again(self, rows: torch.Tensor) -> None:
        """These drones go back to the start, each on a random course."""
        keep = ~rows
        self.position = torch.where(rows[:, None], self._send(START), self.position)
        self.velocity = self.velocity * keep[:, None]
        self.rotation = torch.where(rows[:, None], self._send([1, 0, 0, 0]), self.rotation)
        self.spin = self.spin * keep[:, None]
        self.air_push = self.air_push * keep[:, None]
        self.moment = self.moment * keep
        self.furthest = torch.where(rows, START[0], self.furthest)
        self.checkpoint = torch.where(rows, START[0], self.checkpoint)
        self.checkpoint_moment = self.checkpoint_moment * keep
        new = torch.multinomial(self.likely, self.count, replacement=True)
        self.course_of = torch.where(rows, new, self.course_of)

    def inputs(self) -> torch.Tensor:
        """Like all_inputs in senses/inputs.py."""
        to_middle = torch.stack([-self.position[:, 1], HEIGHT / 2 - self.position[:, 2]], 1)
        w, x, y, z = self.rotation.unbind(1)
        which_way_is_up = torch.stack([2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)], 1)
        parts = [self._look() / RANGE, self.velocity / USUAL_SPEED, to_middle / (WIDTH / 2), which_way_is_up]
        if self.sight.feels_air:
            parts.append(self.air_push / USUAL_AIR_PUSH)
        return torch.cat(parts, 1)

    def next_moment(self, wish: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor]:
        """Like next_moment in flights/flight.py. Returns how many rooms each drone got further, and how its flight ended."""
        near = self._boxes_near()
        wind = self.wind()
        self.moment = self.moment + 1
        ending = torch.zeros(self.count, dtype=torch.long, device=self.device)
        x_at_end = self.position[:, 0]
        push = 0
        for _ in range(STEPS_PER_MOMENT):
            push = push + self._move(wish, wind)
            still = ending == FLYING
            crashed = still & self._touches(near)
            finished = still & ~crashed & (self.position[:, 0] >= FINISH)
            x_at_end = torch.where(still, self.position[:, 0], x_at_end)
            ending = torch.where(crashed, FAILED, torch.where(finished, FINISHED, ending))
        self.air_push = push / STEPS_PER_MOMENT

        before = self.furthest
        self.furthest = torch.maximum(before, x_at_end).clamp(max=FINISH)
        further = x_at_end > self.checkpoint + SMALLEST_PROGRESS
        self.checkpoint = torch.where(further, x_at_end, self.checkpoint)
        self.checkpoint_moment = torch.where(further, self.moment, self.checkpoint_moment)
        too_long = (self.moment - self.checkpoint_moment >= STUCK_AFTER) | (self.moment >= TIME_LIMIT)
        ending = torch.where((ending == FLYING) & too_long, FAILED, ending)
        return (self.furthest - before) / ROOM_LENGTH, ending

    def wind(self) -> torch.Tensor:
        """Like at in world/wind.py."""
        strength, first, far, period, start, lift_period, lift_start, gust_period, gust_length, gust_start, shape = (
            self.wind_numbers[self.course_of].unbind(1)
        )
        seconds, x = self.moment / MOMENTS_PER_SECOND, self.position[:, 0]
        angle = first + far * torch.sin(FULL_TURN * seconds / period + start)
        up = 0.35 * torch.sin(FULL_TURN * seconds / lift_period + lift_start)
        wave = torch.sin(FULL_TURN * (seconds / gust_period - x / gust_length) + gust_start)
        second_wave = torch.sin(FULL_TURN * (seconds / 2.3 - x / 17) + shape)
        speed = strength * (1 + 0.6 * wave + 0.4 * second_wave)
        return speed[:, None] * torch.stack([torch.cos(angle), torch.sin(angle), up], 1)

    def _move(self, wish, wind):
        """Like world/autopilot.py and move in world/drone.py."""
        missing = EAGERNESS * (wish - self.velocity)
        power = (missing[:, 2:] + 9.81).clamp(WEAKEST_PUSH, STRONGEST_PUSH)
        lean = (missing[:, :2] / power).clamp(-STEEPEST_LEAN, STEEPEST_LEAN)
        top = torch.nn.functional.normalize(torch.cat([lean, torch.ones_like(power)], 1))

        w, axis = self.rotation[:, :1], self.rotation[:, 1:]
        half = 2 * torch.linalg.cross(-axis, top)
        seen = top + w * half + torch.linalg.cross(-axis, half)
        wrong_by = torch.stack([-seen[:, 1], seen[:, 0], torch.zeros_like(seen[:, 0])], 1)
        self.spin = self.spin + 0.2 * (8 * wrong_by - self.spin)
        change = torch.cat([-(axis * self.spin).sum(1, keepdim=True), w * self.spin + torch.linalg.cross(axis, self.spin)], 1)
        self.rotation = torch.nn.functional.normalize(self.rotation + change * (TIME_STEP / 2))

        w, x, y, z = self.rotation.unbind(1)
        up = torch.stack([2 * (x * z + w * y), 2 * (y * z - w * x), 1 - 2 * (x * x + y * y)], 1)
        air_push = -AIR_DRAG * (self.velocity - wind)
        gravity = self._send([0, 0, -9.81])
        self.velocity = self.velocity + (up * power + air_push + gravity) * TIME_STEP
        self.position = self.position + self.velocity * TIME_STEP
        return air_push

    def _boxes_near(self):
        room = (self.position[:, 0] / ROOM_LENGTH).long().clamp(0, ROOMS - 1)
        next_room = (room + 1).clamp(max=ROOMS - 1)
        return torch.cat([self.boxes[self.course_of, room], self.boxes[self.course_of, next_room]], 1)

    def _touches(self, near):
        """Like world/crash.py."""
        x, y, z = self.position.unbind(1)
        closest = torch.maximum(torch.minimum(self.position[:, None], near[..., 3:]), near[..., :3])
        box = (((self.position[:, None] - closest) ** 2).sum(2) < RADIUS * RADIUS).any(1)
        return box | (z > HEIGHT - RADIUS) | (z < RADIUS) | (y.abs() > WIDTH / 2 - RADIUS) | (x < RADIUS)

    def _look(self):
        """Like measure in senses/lasers.py."""
        near, here = self._boxes_near(), self.position
        to_low = (near[..., None, :3] - here[:, None, None]) * self.per_metre
        to_high = (near[..., None, 3:] - here[:, None, None]) * self.per_metre
        goes_in = torch.minimum(to_low, to_high).amax(3)  # sorted as [drone, box, laser]
        comes_out = torch.maximum(to_low, to_high).amin(3)
        hits = torch.where((goes_in > comes_out) | (goes_in <= 0), RANGE, goes_in).amin(1)
        low, high = self._send([-WIDTH / 2, 0]), self._send([WIDTH / 2, HEIGHT])
        walls = torch.maximum((low - here[:, None, 1:]) * self.per_metre[:, 1:], (high - here[:, None, 1:]) * self.per_metre[:, 1:])
        return torch.minimum(hits, walls.amin(2)).clamp(max=RANGE)

    def _send(self, numbers) -> torch.Tensor:
        return torch.as_tensor(np.asarray(numbers, np.float32), device=self.device)
