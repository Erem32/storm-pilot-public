import numpy as np
import pytest

from storm_pilot.flights.flight import CRASHED, ENDINGS, FINISHED, FLYING, STUCK, Flight
from storm_pilot.flights.record import record
from storm_pilot.pilots.brain import BrainPilot, random_brains
from storm_pilot.pilots.straight import straight_ahead
from storm_pilot.world.corridor import HEIGHT, LENGTH, WIDTH
from storm_pilot.world.course import NO_BOX, Course, build_course
from storm_pilot.world.drone import spread_out


def empty_course():
    return Course(0, 0, np.full((10, 4, 6), NO_BOX, np.float32), [""] * 10)


def fly_to_the_end(pilot, courses, course_of):
    flight = Flight(pilot, courses, np.array(course_of))
    while len(flight.numbers):
        flight.next_moment()
        flight.remove_ended()
    return flight


def always(*wish):
    return lambda inputs, numbers: np.tile(np.array(wish, np.float32), (len(inputs), 1))


def test_straight_ahead_finishes_an_empty_corridor():
    flight = fly_to_the_end(straight_ahead, [empty_course()], [0])
    assert flight.ending[0] == FINISHED
    assert flight.furthest[0] >= LENGTH


def test_hovering_counts_as_stuck():
    flight = fly_to_the_end(always(0, 0, 0), [empty_course()], [0])
    assert flight.ending[0] == STUCK


@pytest.mark.parametrize("wish", [(1, 4, 0), (1, 0, 4), (1, 0, -4), (-4, 0, 0)])
def test_flying_into_the_corridor_itself_is_a_crash(wish):
    assert fly_to_the_end(always(*wish), [empty_course()], [0]).ending[0] == CRASHED


def test_a_drone_flies_the_same_alone_and_in_a_group():
    courses = [build_course(seed, 2.5) for seed in range(20)]
    group = fly_to_the_end(straight_ahead, courses, range(20))
    for number in range(20):
        alone = fly_to_the_end(straight_ahead, [courses[number]], [0])
        assert alone.furthest[0] == group.furthest[number]
        assert alone.ended_at[0] == group.ended_at[number]


@pytest.mark.parametrize("seed", range(12))
def test_a_wreck_stays_in_the_corridor_and_ends_on_the_floor(seed):
    header, arrays = record(straight_ahead, build_course(seed, 1.8))
    assert header["results"][0]["ending"] == ENDINGS[CRASHED]
    position = arrays["position"][:, 0]
    assert np.all(np.abs(position[:, 1]) <= WIDTH / 2) and np.all((position[:, 2] > 0) & (position[:, 2] <= HEIGHT))
    for box in header["course"]["boxes"]:
        inside = (position > np.array(box[:3]) + 0.02) & (position < np.array(box[3:]) - 0.02)
        assert not inside.all(axis=1).any(), "the wreck is inside a box"


def test_every_saved_laser_ends_on_a_surface_or_at_its_range():
    header, arrays = record(straight_ahead, build_course(5, 2.5))
    low = np.array(header["course"]["boxes"])[:, :3]
    high = np.array(header["course"]["boxes"])[:, 3:]
    directions = np.array(header["lasers"]["directions"])
    for moment in range(header["results"][0]["moment"]):
        ends = arrays["position"][moment, 0] + directions * arrays["lasers"][moment, 0, :, None]
        to_boxes = np.linalg.norm(ends[:, None] - np.clip(ends[:, None], low, high), axis=2).min(axis=1)
        to_corridor = np.minimum(WIDTH / 2 - np.abs(ends[:, 1]), np.minimum(ends[:, 2], HEIGHT - ends[:, 2]))
        at_range = arrays["lasers"][moment, 0] == header["lasers"]["range"]
        assert np.all(at_range | (to_boxes < 0.01) | (np.abs(to_corridor) < 0.01))


def test_the_same_flight_twice_gives_the_same_numbers():
    course = build_course(3, 2.5)
    first, second = record(straight_ahead, course)[1], record(straight_ahead, course)[1]
    assert np.array_equal(first["position"], second["position"])


def test_a_recorded_swarm_can_be_looked_into():
    pilot = BrainPilot(random_brains(40, np.random.default_rng(2)))
    header, arrays = record(pilot, build_course(1, 3.2), count=40)
    metres = [result["metres"] for result in header["results"]]
    best, *_ = header["watched"]
    assert best["label"] == "Best" and metres[best["number"]] == max(metres)
    moments = len(arrays["position"])
    assert arrays["position"].shape == (moments, 40, 3)
    assert arrays["lasers"].shape == (moments, len(header["watched"]), 17)
    assert arrays["cells"].shape == (moments, len(header["watched"]), 8)


def test_a_swarm_can_start_at_different_places():
    places = spread_out(50)
    flight = Flight(straight_ahead, [build_course(1, 3.2)], np.zeros(50, int), start_at=places)
    assert len(np.unique(places, axis=0)) == 50
    flight.next_moment()
    assert (flight.ending == FLYING).all(), "nobody starts inside a wall"
