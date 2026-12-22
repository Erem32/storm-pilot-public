"""Lets drones fly with a brain that tries things out, and remembers everything that happened."""

from dataclasses import dataclass

import numpy as np
import torch

from storm_pilot.flights.flight import FINISHED, Flight
from storm_pilot.senses.lasers import Sight
from storm_pilot.training.network import Actor, Critic, to_speed
from storm_pilot.world.corridor import ROOM_LENGTH
from storm_pilot.world.course import Course

LOOK_AHEAD = 0.99  # how much a reward counts one moment earlier. 100 moments later, it still counts about a third
TRUST = 0.95  # how much to trust what really happened, compared to the guess of the critic


@dataclass
class Experience:
    """One row for every decision of every drone."""

    inputs: torch.Tensor
    decisions: torch.Tensor
    chances: torch.Tensor  # how likely each decision was (as a logarithm)
    better_than_expected: torch.Tensor
    rooms_to_come: torch.Tensor  # what the critic should have guessed
    finished: float  # part of the flights
    rooms: float  # average
    critic_inputs: torch.Tensor | None = None  # if the critic may know more than the drone


class CuriousPilot:
    """Decides like the actor, plus some chance. Without chance it would never find out if something else is better."""

    def __init__(self, actor: Actor, critic: Critic, spread: torch.Tensor):
        self.actor, self.critic, self.spread = actor, critic, spread

    @torch.no_grad()
    def __call__(self, inputs: np.ndarray, numbers: np.ndarray) -> np.ndarray:
        self.inputs = torch.from_numpy(inputs.astype(np.float32))
        chance = torch.distributions.Normal(self.actor(self.inputs), self.spread)
        self.decision = chance.sample()
        self.chance = chance.log_prob(self.decision).sum(1)
        self.guess = self.critic(self.inputs)
        return to_speed(self.decision.numpy())


def collect(actor: Actor, critic: Critic, spread: torch.Tensor, courses: list[Course], drones: int, sight: Sight):
    """All drones fly from the start until they crash or finish. The reward is the same as for evolution: rooms."""
    pilot = CuriousPilot(actor, critic, spread)
    flight = Flight(pilot, courses, np.arange(drones) % len(courses), sight)
    moments = []
    while len(flight.numbers):
        numbers = flight.numbers
        before = flight.furthest[numbers].copy()
        flight.next_moment()
        reward = (flight.furthest[numbers] - before) / ROOM_LENGTH
        moments.append((numbers, pilot.inputs, pilot.decision, pilot.chance, pilot.guess, torch.from_numpy(reward)))
        flight.remove_ended()

    better = _better_than_expected(moments, drones)
    guesses = torch.cat([moment[4] for moment in moments])
    return Experience(
        inputs=torch.cat([moment[1] for moment in moments]),
        decisions=torch.cat([moment[2] for moment in moments]),
        chances=torch.cat([moment[3] for moment in moments]),
        better_than_expected=better,
        rooms_to_come=better + guesses,
        finished=float((flight.ending == FINISHED).mean()),
        rooms=float(flight.furthest.mean() / ROOM_LENGTH),
    )


def _better_than_expected(moments: list, drones: int) -> torch.Tensor:
    """Was a decision better than the critic's guess? This goes backwards, because the results come after the decisions."""
    next_guess, next_better = torch.zeros(drones), torch.zeros(drones)  # nothing comes after the end of a flight
    results = []
    for numbers, _, _, _, guess, reward in reversed(moments):
        surprise = reward + LOOK_AHEAD * next_guess[numbers] - guess
        better = surprise + LOOK_AHEAD * TRUST * next_better[numbers]
        next_guess[numbers], next_better[numbers] = guess, better
        results.append(better)
    return torch.cat(results[::-1])
