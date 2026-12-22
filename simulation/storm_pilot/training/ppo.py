"""The rival: deep reinforcement learning with PPO (Proximal Policy Optimization), the usual method for robots.

Evolution changes brains by chance and keeps the best. PPO has only one brain. Its drones try slightly different things,
and then every weight moves a little towards the decisions that worked better than expected.
"""

import json
import time
from dataclasses import asdict, dataclass

import numpy as np
import torch

from storm_pilot.flights.save import RUNS, update_list
from storm_pilot.pilots.brain import CELLS
from storm_pilot.senses.inputs import inputs_of
from storm_pilot.senses.lasers import SIGHTS
from storm_pilot.training.experience import Experience, collect
from storm_pilot.training.ladder import Ladder
from storm_pilot.training.network import Actor, Critic, DeepActor
from storm_pilot.world.course import TIGHTEST_GAP

REPEAT = 8  # how often it learns from the same flights
AT_ONCE = 4096  # decisions per learning step
BIGGEST_STEP = 0.2  # a decision may get at most 20% more or less likely before we need new flights
FAR_ENOUGH = 0.02  # stop earlier if the brain has already changed this much


@dataclass(frozen=True)
class PpoSettings:
    name: str
    seed: int = 1
    rounds: int = 300
    drones: int = 500
    courses: int = 50
    cells: int = CELLS
    speed: float = 3e-3  # how big a learning step is, at the start
    tightest: float = TIGHTEST_GAP
    wind: float = 0
    sight: str = "normal"


def train_ppo(settings: PpoSettings) -> np.ndarray:
    """Returns the finished brain, in the form that BrainPilot expects."""
    folder = RUNS / settings.name
    if folder.exists():
        raise SystemExit(f"runs/{settings.name} already exists. Choose another name, or delete it first.")
    torch.manual_seed(settings.seed)
    torch.set_num_threads(1)  # the networks are so small that more threads only get in each other's way
    random = np.random.default_rng(settings.seed)
    sight = SIGHTS[settings.sight]
    inputs = inputs_of(sight)

    actor, critic = Actor(inputs, settings.cells), Critic(inputs)
    spread = torch.nn.Parameter(torch.full((3,), -0.7))  # how much chance is in a decision (as a logarithm)
    learner = torch.optim.Adam([*actor.parameters(), *critic.parameters(), spread], lr=settings.speed)
    ladder = Ladder(settings.tightest, settings.wind)
    history = []

    for number in range(1, settings.rounds + 1):
        started = time.perf_counter()
        learner.param_groups[0]["lr"] = settings.speed * (1 - 0.9 * (number - 1) / settings.rounds)  # smaller and smaller
        courses = ladder.next_courses(settings.courses, random)
        flights = collect(actor, critic, spread.detach().exp(), courses, settings.drones, sight)
        learn(actor, critic, spread, learner, flights)

        history.append(
            {
                "generation": number,
                "gap": round(ladder.gap, 2),
                "wind": round(ladder.wind, 1),
                "middle": round(flights.rooms, 2),
                "best_finished": round(flights.finished, 3),
            }
        )
        print(
            f"round {number:3}: gaps {ladder.gap:.2f} m, wind {ladder.wind:4.1f} m/s, {flights.rooms:5.2f} rooms, "
            f"finished {flights.finished:4.0%}, chance {spread.detach().exp().mean():.2f}   ({time.perf_counter() - started:.1f} s)",
            flush=True,
        )
        ladder.climb(flights.finished)
        folder.mkdir(parents=True, exist_ok=True)
        run = {"settings": asdict(settings), "history": history}
        (folder / "run.json").write_text(json.dumps(run), encoding="utf-8")

    brain = actor.as_brain()
    np.save(folder / "best.npy", brain)
    update_list()
    return brain


def learn(
    actor: Actor | DeepActor,
    critic: Critic,
    spread: torch.Tensor,
    learner: torch.optim.Optimizer,
    flights: Experience,
    repeat: int = REPEAT,
    at_once: int = AT_ONCE,
) -> None:
    critic_inputs = flights.inputs if flights.critic_inputs is None else flights.critic_inputs
    better = flights.better_than_expected
    better = (better - better.mean()) / (better.std() + 1e-8)
    for _ in range(repeat):
        for rows in torch.randperm(len(better), device=better.device).split(at_once):
            chance = torch.distributions.Normal(actor(flights.inputs[rows]), spread.exp())
            change = chance.log_prob(flights.decisions[rows]).sum(1) - flights.chances[rows]
            ratio = change.exp()  # 1.1 means: this decision is now 10% more likely than when it was made
            limited = ratio.clamp(1 - BIGGEST_STEP, 1 + BIGGEST_STEP)
            # Make good decisions more likely and bad ones less, but never by more than BIGGEST_STEP.
            wrong_decisions = -torch.min(ratio * better[rows], limited * better[rows]).mean()
            wrong_guesses = ((critic(critic_inputs[rows]) - flights.rooms_to_come[rows]) ** 2).mean()

            learner.zero_grad()
            (wrong_decisions + 0.5 * wrong_guesses).backward()
            torch.nn.utils.clip_grad_norm_(learner.param_groups[0]["params"], 0.5)
            learner.step()
        if (ratio - 1 - change).mean() > FAR_ENOUGH:
            return
