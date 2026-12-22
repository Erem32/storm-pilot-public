import numpy as np
import pytest

from storm_pilot.senses.lasers import BLINDFOLD, MORE, NORMAL, RANGE, look, measure
from storm_pilot.world.corridor import HEIGHT, WIDTH
from storm_pilot.world.course import NO_BOX, boxes_near, build_course

MIDDLE, UP, DOWN = 7, 15, 16  # numbers of three lasers


def measure_one(position, box=NO_BOX):
    return measure(np.array([position], np.float32), np.array([[box]], np.float32), NORMAL.directions)[0]


def test_the_middle_laser_measures_the_distance_to_a_wall_in_front():
    assert measure_one([5, 0, 2], [8, -1, 0, 9, 1, 4])[MIDDLE] == pytest.approx(3, abs=0.01)


def test_it_looks_past_a_box_that_is_not_in_front():
    assert measure_one([5, 0, 2], [8, 1, 0, 9, 2, 4])[MIDDLE] == RANGE


def test_it_doesnt_see_what_is_behind():
    assert measure_one([5, 0, 2], [1, -1, 0, 2, 1, 4])[MIDDLE] == RANGE


def test_a_blindfolded_drone_sees_nothing():
    position, wall = np.array([[5, 0, 2]], np.float32), np.array([[[6, -3, 0, 7, 3, 4]]], np.float32)
    assert np.all(look(position, wall, BLINDFOLD) == RANGE)
    assert look(position, wall, NORMAL)[0, MIDDLE] == pytest.approx(1, abs=0.01)


def test_floor_and_ceiling():
    distances = measure_one([5, 0, 1.5])
    assert distances[UP] == pytest.approx(HEIGHT - 1.5, abs=0.01)
    assert distances[DOWN] == pytest.approx(1.5, abs=0.01)


def test_the_clever_way_agrees_with_walking_along_the_laser():
    """The slow and simple way: walk along every laser in steps of 1 cm until something is in the way."""
    random = np.random.default_rng(0)
    steps = np.arange(0, RANGE, 0.01)
    for seed in range(8):
        course = build_course(seed, 2.2)
        position = np.array([[random.uniform(2, 70), random.uniform(-2.5, 2.5), random.uniform(0.3, 3.7)]], np.float32)
        near = boxes_near(course.boxes[None], np.array([0]), position[:, 0])
        in_a_box = ((position[0] > near[0, :, :3]) & (position[0] < near[0, :, 3:])).all(axis=1).any()
        if in_a_box:
            continue
        for direction, distance in zip(MORE.directions, measure(position, near, MORE.directions)[0]):
            points = position[0] + steps[:, None] * direction
            blocked = (np.abs(points[:, 1]) > WIDTH / 2) | (points[:, 2] < 0) | (points[:, 2] > HEIGHT)
            for box in near[0]:
                blocked |= ((points > box[:3]) & (points < box[3:])).all(axis=1)
            walked = steps[np.argmax(blocked)] if blocked.any() else RANGE
            assert distance == pytest.approx(walked, abs=0.03)
