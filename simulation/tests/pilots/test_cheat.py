import numpy as np

from storm_pilot.flights.flight import FINISHED
from storm_pilot.pilots.cheat import FORWARD, Cheat, plan_path
from storm_pilot.world.course import build_course
from storm_pilot.world.crash import NOTHING, what_it_touches


def test_the_planned_path_touches_nothing():
    course = build_course(7, gap=2.5)
    inside = (FORWARD > 0.5) & (FORWARD < 79)
    places = np.column_stack([FORWARD, plan_path(course)])[inside].astype(np.float32)
    all_boxes = np.broadcast_to(course.boxes.reshape(1, -1, 6), (len(places), 40, 6))
    assert (what_it_touches(places, all_boxes) == NOTHING).all()


def test_it_finishes_even_in_wind():
    courses = [build_course(seed, gap=2.5, wind=5) for seed in range(8)]
    assert (Cheat(courses).fly(courses).ending == FINISHED).all()
