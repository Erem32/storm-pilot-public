import numpy as np
import pytest

torch = pytest.importorskip("torch", reason="PyTorch is only needed for the rival")

from storm_pilot.flights.flight import Flight
from storm_pilot.pilots.brain import BrainPilot
from storm_pilot.senses.lasers import NORMAL
from storm_pilot.training import experience
from storm_pilot.training.experience import collect
from storm_pilot.training.network import Actor, Critic, to_speed
from storm_pilot.training.ppo import learn
from storm_pilot.world.corridor import ROOM_LENGTH
from storm_pilot.world.course import NO_BOX, Course, build_course
from storm_pilot.world.drone import START


torch.set_num_threads(1)  # like in the real training. More threads only get in each other's way
EMPTY = Course(0, 0, np.full((10, 4, 6), NO_BOX, np.float32), [""] * 10)


class TorchPilot:
    """Flies directly with the PyTorch network."""

    def __init__(self, actor):
        self.actor = actor

    def __call__(self, inputs, numbers):
        with torch.no_grad():
            return to_speed(self.actor(torch.from_numpy(inputs)).numpy())


def fly(pilot, courses):
    flight = Flight(pilot, courses, np.arange(len(courses)))
    while len(flight.numbers):
        flight.next_moment()
        flight.remove_ended()
    return flight


@pytest.mark.parametrize("cells", [8, 32])
def test_the_same_brain_flies_the_same_way_in_pytorch_and_numpy(cells):
    torch.manual_seed(3)
    actor = Actor(25, cells)
    with torch.no_grad():
        actor.to_wish.bias[0] = 1  # flies forward, so something happens
    courses = [build_course(seed, 3.2) for seed in range(20)]
    a = fly(TorchPilot(actor), courses)
    b = fly(BrainPilot(actor.as_brain()[None], brain_of=np.zeros(20, int)), courses)
    assert np.array_equal(a.ending, b.ending) and np.array_equal(a.touched, b.touched)
    assert np.allclose(a.end_position, b.end_position, atol=0.01)


def test_all_rewards_of_a_flight_add_up_to_its_rooms(monkeypatch):
    monkeypatch.setattr(experience, "LOOK_AHEAD", 1.0)  # later rewards count just as much
    monkeypatch.setattr(experience, "TRUST", 1.0)
    torch.manual_seed(0)
    actor, critic = Actor(25), Critic(25)
    with torch.no_grad():
        actor.to_wish.bias[0] = 1
    flights = collect(actor, critic, torch.full((3,), 0.1), [build_course(5, 3.2)], drones=30, sight=NORMAL)

    rooms_at_the_start = START[0] / ROOM_LENGTH
    assert flights.rooms_to_come[:30].mean().item() == pytest.approx(flights.rooms - rooms_at_the_start, abs=1e-3)


def test_it_learns_to_fly_through_an_empty_corridor():
    torch.manual_seed(1)
    actor, critic, spread = Actor(25), Critic(25), torch.nn.Parameter(torch.full((3,), -0.7))
    learner = torch.optim.Adam([*actor.parameters(), *critic.parameters(), spread], lr=3e-3)
    finished = []
    for _ in range(12):
        flights = collect(actor, critic, spread.detach().exp(), [EMPTY], drones=60, sight=NORMAL)
        learn(actor, critic, spread, learner, flights)
        finished.append(flights.finished)
    assert finished[0] < 0.1 and finished[-1] > 0.9, finished
