import numpy as np
import pytest

from storm_pilot.world.corridor import HEIGHT, ROOM_LENGTH, ROOMS, WIDTH
from storm_pilot.world.course import NO_BOX, TIGHTEST_GAP, WIDEST_GAP, build_course


def real_boxes(room):
    return room[room[:, 0] != NO_BOX[0]]


def test_the_same_seed_gives_the_same_course():
    first, second = build_course(7, 2.5), build_course(7, 2.5)
    assert np.array_equal(first.boxes, second.boxes)
    assert not np.array_equal(first.boxes, build_course(8, 2.5).boxes)


@pytest.mark.parametrize("gap", [WIDEST_GAP, TIGHTEST_GAP])
def test_every_obstacle_stays_inside_its_room(gap):
    for seed in range(50):
        course = build_course(seed, gap)
        assert len(real_boxes(course.boxes[0])) == 0, "the first room is empty"
        for number in range(1, ROOMS):
            boxes = real_boxes(course.boxes[number])
            assert len(boxes) >= 1
            assert np.all(boxes[:, :3] < boxes[:, 3:]), "every box has a size"
            assert np.all(boxes[:, 0] >= number * ROOM_LENGTH) and np.all(boxes[:, 3] <= (number + 1) * ROOM_LENGTH)
            assert np.all(np.abs(boxes[:, [1, 4]]) <= WIDTH / 2) and np.all(boxes[:, [2, 5]] <= HEIGHT)


def test_all_four_obstacles_appear():
    names = {name for seed in range(10) for name in build_course(seed, 2.5).obstacles}
    assert names == {"", "window wall", "pillars", "bar", "half wall"}


def test_a_drone_fits_through_every_tight_obstacle():
    """Looks at each obstacle from the front and searches for a point where the ball of 0.2 m touches nothing."""
    y, z = np.meshgrid(np.arange(-2.8, 2.8, 0.05), np.arange(0.2, 3.8, 0.05))
    for seed in range(30):
        course = build_course(seed, TIGHTEST_GAP)
        for number in range(1, ROOMS):
            free = np.ones_like(y, bool)
            for _, y1, z1, _, y2, z2 in real_boxes(course.boxes[number]):
                free &= np.hypot(y - np.clip(y, y1, y2), z - np.clip(z, z1, z2)) > 0.2
            assert free.any(), f"seed {seed}, room {number}: {course.obstacles[number]}"
