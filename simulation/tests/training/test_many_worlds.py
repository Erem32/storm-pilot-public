import numpy as np
import pytest

from storm_pilot.flights.flight import FINISHED, Flight
from storm_pilot.pilots.rules import FASTEST
from storm_pilot.senses.lasers import CHAMPION
from storm_pilot.world.course import build_course

torch = pytest.importorskip("torch")


def careful(inputs, dead_end):
    """Simple enough to be written once for both worlds: fly forward, away from close things and against the wind."""
    lasers, air_push = inputs[:, :91], inputs[:, -3:]
    away = (lasers - 1) @ dead_end
    away[:, 0] = FASTEST
    return away - air_push


def test_both_worlds_are_the_same():
    """The same 200 drones fly in the normal world and in the copy for the graphics card."""
    from storm_pilot.training.many_worlds import ManyWorlds

    torch.set_num_threads(4)
    courses = [build_course(seed, 3.2, wind=5) for seed in range(200)]
    directions = CHAMPION.directions[:91] * 0.25

    flight = Flight(lambda inputs, numbers: careful(inputs, directions), courses, np.arange(200), CHAMPION)
    copy = ManyWorlds(200, courses, CHAMPION, device="cpu")
    copy.course_of = torch.arange(200)
    ending, metres = np.zeros(200, int), np.zeros(200)

    for _ in range(600):
        if len(flight.numbers):
            flight.next_moment()
            flight.remove_ended()
        _, now = copy.next_moment(careful(copy.inputs(), torch.from_numpy(directions)))
        new = (ending == 0) & (now.numpy() > 0)
        ending[new], metres[new] = now.numpy()[new], copy.furthest.numpy()[new]
        if ending.all():
            break

    assert metres.mean() > 12, "they must fly far enough to meet some obstacles"
    same = np.abs(flight.furthest - metres) < 0.01
    assert same.mean() > 0.98, "a tiny difference in rounding can decide a very close call, but not more"
    assert np.array_equal((flight.ending == FINISHED)[same], (ending == 1)[same])
