from storm_pilot.flights.measure import MEDIUM, measure_pilot
from storm_pilot.pilots.straight import straight_ahead


def test_it_knows_where_a_pilot_gets_stuck():
    """A half wall leaves 2.5 m free at one side of a 6 m corridor. The middle is always blocked, so nobody who flies
    straight gets past it. Pillars sometimes leave the middle free."""
    score = measure_pilot(straight_ahead, MEDIUM, courses=100)
    assert score.lost_at["half wall"] == 1
    assert 0 < score.lost_at["pillars"] < 1
