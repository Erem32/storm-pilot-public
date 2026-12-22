import numpy as np

from storm_pilot.flights.record import record
from storm_pilot.pilots.brain import BrainPilot, random_brains
from storm_pilot.pilots.rules import follow_rules
from storm_pilot.pilots.team import Team
from storm_pilot.world.course import build_course


def test_everybody_flies_in_a_team_exactly_like_alone():
    course = build_course(seed=4, gap=3.2, wind=8)
    brain = BrainPilot(random_brains(1, np.random.default_rng(2)))
    together, arrays = record(Team([follow_rules, brain]), course, count=2, names=["Rules", "Brain"])
    for number, pilot in enumerate([follow_rules, brain]):
        alone, _ = record(pilot, course)
        assert together["results"][number] == alone["results"][0]

    assert [drone["label"] for drone in together["watched"]] == ["Rules", "Brain"]
    assert [drone["brain"] for drone in together["watched"]] == [False, True]
    assert not arrays["cells"][:, 0].any() and arrays["cells"][:, 1].any()
