from storm_pilot.flights.measure import EASY, measure_pilot
from storm_pilot.pilots.rules import follow_rules
from storm_pilot.pilots.straight import straight_ahead


def test_the_rules_finish_most_easy_courses():
    assert measure_pilot(follow_rules, EASY, courses=100).finished > 0.5


def test_flying_straight_ahead_rarely_works():
    # About 1 in 9 easy courses happens to have a free line down the middle.
    assert measure_pilot(straight_ahead, EASY, courses=100).finished < 0.2
