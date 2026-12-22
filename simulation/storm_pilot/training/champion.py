"""The champion: the best drone we can train. It learns with PPO like the rival, with five advantages:

1. Better eyes: 93 lasers, close together in the middle.
2. It feels how hard the air pushes it.
3. A bigger brain, with two layers of cells.
4. Far more practice: 32,768 drones at once on the graphics card.
5. Crashing hurts, and there is no reason to hurry.

The critic even knows the exact wind. That is allowed, because it only helps while learning and never flies.
"""

import json
import time
from dataclasses import asdict, dataclass

import numpy as np
import torch

from storm_pilot.flights.measure import TRAINING
from storm_pilot.flights.save import RUNS, update_list
from storm_pilot.pilots.deep_brain import DeepBrainPilot
from storm_pilot.senses.inputs import inputs_of
from storm_pilot.senses.lasers import SIGHTS
from storm_pilot.training.experience import TRUST, Experience
from storm_pilot.training.many_worlds import FINISHED, FLYING, ManyWorlds
from storm_pilot.training.network import Critic, DeepActor
from storm_pilot.training.ppo import learn
from storm_pilot.world.corridor import LENGTH
from storm_pilot.world.course import TIGHTEST_GAP, WIDEST_GAP, build_course
from storm_pilot.world.wind import STORM

PATIENCE = 0.996  # how much a reward counts one moment earlier. The rival has 0.99, which made drones hurry and crash
CRASH = 2.0  # rooms that a crash costs. Getting stuck costs the same

READY = 0.5  # this part of the hardest flights must succeed before it gets harder
STEP = 0.08  # of the way from the easiest to the hardest
WAIT = 5  # rounds between two steps
ENOUGH_FLIGHTS = 3000  # before we believe the number


@dataclass(frozen=True)
class ChampionSettings:
    name: str
    seed: int = 1
    rounds: int = 900
    drones: int = 32_768
    moments: int = 32  # how long all drones fly before the brain learns again
    courses: int = 40_000
    layers: tuple[int, ...] = (256, 256)  # cells
    speed: float = 1e-3  # how big a learning step is, at the start
    wind: float = STORM
    sight: str = "champion"
    device: str = "cuda"


class Difficulty:
    """All courses are ready from the start, from easy to hard. Growing means that harder ones may be chosen too."""

    def __init__(self, settings: ChampionSettings, random: np.random.Generator):
        # Two numbers from 0 to 1 per course: how tight the gaps are, and how strong the wind is.
        self.hardness = random.random((settings.courses, 2))
        eighth = settings.courses // 8
        self.hardness[:eighth] = 1  # the hardest and the easiest kind are rare by chance,
        self.hardness[eighth : 2 * eighth] = 0  # but one needs the most practice, and the other comes first
        seeds = TRAINING + random.choice(900_000, settings.courses, replace=False)
        self.courses = [
            build_course(int(seed), WIDEST_GAP - tight * (WIDEST_GAP - TIGHTEST_GAP), windy * settings.wind)
            for seed, (tight, windy) in zip(seeds, self.hardness)
        ]
        self.level = 0.0
        self.waited = 0
        self.succeeded = self.failed = 0
        self.finished = 0.0  # part of the hardest flights, from the last count

    def likely(self) -> tuple[np.ndarray, np.ndarray]:
        """How often each course is chosen: half of the flights go to the hardest ones. Also returns which ones those are."""
        allowed = (self.hardness <= self.level + 0.02).all(axis=1)
        hardest = allowed & (self.hardness >= self.level - 0.12).all(axis=1)
        return allowed / allowed.sum() + hardest / hardest.sum(), hardest

    def count(self, succeeded: int, failed: int) -> bool:
        """Call this after every round with the results on the hardest courses. Returns True if it just got harder."""
        self.waited += 1
        self.succeeded += succeeded
        self.failed += failed
        if self.succeeded + self.failed < ENOUGH_FLIGHTS:
            return False
        self.finished = self.succeeded / (self.succeeded + self.failed)
        self.succeeded = self.failed = 0
        if self.level == 1 or self.finished < READY or self.waited < WAIT:
            return False
        self.level = min(1, self.level + STEP)
        self.waited = 0
        return True


def train_champion(settings: ChampionSettings) -> DeepBrainPilot:
    folder = RUNS / settings.name
    if folder.exists():
        raise SystemExit(f"runs/{settings.name} already exists. Choose another name, or delete it first.")
    torch.manual_seed(settings.seed)
    sight = SIGHTS[settings.sight]
    difficulty = Difficulty(settings, np.random.default_rng(settings.seed))
    worlds = ManyWorlds(settings.drones, difficulty.courses, sight, settings.device)
    hardest = _choose_courses(worlds, difficulty)
    worlds.start_again(torch.ones(settings.drones, dtype=torch.bool, device=settings.device))

    actor = DeepActor(inputs_of(sight), list(settings.layers)).to(settings.device)
    critic = Critic(inputs_of(sight) + SECRETS, cells=256).to(settings.device)
    spread = torch.nn.Parameter(torch.full((3,), -0.7, device=settings.device))  # as in ppo.py
    learner = torch.optim.Adam([*actor.parameters(), *critic.parameters(), spread], lr=settings.speed, eps=1e-5)
    history = []
    folder.mkdir(parents=True)

    for number in range(1, settings.rounds + 1):
        started = time.perf_counter()
        learner.param_groups[0]["lr"] = settings.speed * max(0.03, 1 - (number - 1) / settings.rounds)
        flights, succeeded, failed = fly_together(worlds, actor, critic, spread.detach().exp(), settings.moments, hardest)
        learn(actor, critic, spread, learner, flights, repeat=4, at_once=settings.drones)

        history.append(
            {
                "generation": number,
                "gap": round(WIDEST_GAP - difficulty.level * (WIDEST_GAP - TIGHTEST_GAP), 2),
                "wind": round(difficulty.level * settings.wind, 1),
                "best_finished": round(difficulty.finished, 3),
            }
        )
        if difficulty.count(succeeded, failed):
            hardest = _choose_courses(worlds, difficulty)
        if number % 10 == 0 or number == settings.rounds:
            _save(folder, settings, history, actor, number)
            print(
                f"round {number:4}: gaps {history[-1]['gap']:.2f} m, wind {history[-1]['wind']:4.1f} m/s, hardest courses finished "
                f"{difficulty.finished:4.0%}, chance {spread.detach().exp().mean():.2f}   ({time.perf_counter() - started:.1f} s)",
                flush=True,
            )
    update_list()
    return actor.as_pilot()


SECRETS = 5  # numbers that only the critic knows


@torch.no_grad()
def _all_the_critic_knows(worlds: ManyWorlds, inputs: torch.Tensor) -> torch.Tensor:
    average_wind = worlds.wind_numbers[worlds.course_of, :1]
    return torch.cat([inputs, worlds.wind() / STORM, average_wind / STORM, worlds.position[:, :1] / LENGTH], 1)


@torch.no_grad()
def fly_together(worlds, actor, critic, spread, moments: int, hardest: torch.Tensor) -> tuple[Experience, int, int]:
    """All drones fly on for some moments. Whoever crashes or finishes starts again at once, on another course.

    Also returns how many flights on the hardest courses succeeded and failed.
    """
    seen, known, decisions, chances, guesses, rewards, goes_on = ([] for _ in range(7))
    succeeded = failed = 0
    for _ in range(moments):
        inputs = worlds.inputs()
        everything = _all_the_critic_knows(worlds, inputs)
        chance = torch.distributions.Normal(actor(inputs), spread)
        decision = chance.sample()
        seen.append(inputs)
        known.append(everything)
        decisions.append(decision)
        chances.append(chance.log_prob(decision).sum(1))
        guesses.append(critic(everything))

        reward, ending = worlds.next_moment(decision.clamp(-1, 1) * worlds.fastest)
        rewards.append(reward - CRASH * ((ending != FLYING) & (ending != FINISHED)))
        goes_on.append((ending == FLYING).float())
        counted = hardest[worlds.course_of]
        succeeded = succeeded + (counted & (ending == FINISHED)).sum()
        failed = failed + (counted & (ending != FINISHED) & (ending != FLYING)).sum()
        worlds.start_again(ending != FLYING)

    better = _better_than_expected(rewards, guesses, goes_on, critic(_all_the_critic_knows(worlds, worlds.inputs())))
    flights = Experience(
        inputs=torch.cat(seen),
        critic_inputs=torch.cat(known),
        decisions=torch.cat(decisions),
        chances=torch.cat(chances),
        better_than_expected=better,
        rooms_to_come=better + torch.cat(guesses),
        finished=0,
        rooms=0,
    )
    return flights, int(succeeded), int(failed)


def _better_than_expected(rewards, guesses, goes_on, next_guess) -> torch.Tensor:
    """Like in experience.py, but the flights don't end with the round. The critic guesses what would still come."""
    next_better = torch.zeros_like(next_guess)
    results = []
    for reward, guess, alive in zip(reversed(rewards), reversed(guesses), reversed(goes_on)):
        surprise = reward + PATIENCE * next_guess * alive - guess
        next_better = surprise + PATIENCE * TRUST * next_better * alive
        next_guess = guess
        results.append(next_better)
    return torch.cat(results[::-1])


def _choose_courses(worlds: ManyWorlds, difficulty: Difficulty) -> torch.Tensor:
    likely, hardest = difficulty.likely()
    worlds.likely = torch.as_tensor(likely, dtype=torch.float32, device=worlds.device)
    return torch.as_tensor(hardest, device=worlds.device)


def _save(folder, settings, history, actor, number) -> None:
    pilot = actor.as_pilot()
    pilot.save(folder / "best.npz")
    if number % 100 == 0:  # so we can film later how it learned
        pilot.save(folder / f"round-{number:04}.npz")
    run = {"settings": asdict(settings), "history": history}
    (folder / "run.json").write_text(json.dumps(run), encoding="utf-8")
