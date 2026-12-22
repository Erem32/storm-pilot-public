"""One training run: fly, score, make the next generation, repeat. Everything it learns goes into runs/<name>/."""

import json
import multiprocessing
import os
import time
from collections.abc import Callable
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict, dataclass
from itertools import repeat

import numpy as np

from storm_pilot.flights.measure import CHOOSING, MEDIUM, SHOW
from storm_pilot.flights.record import record
from storm_pilot.flights.save import RUNS, save_flight, update_list
from storm_pilot.pilots.brain import CELLS, BrainPilot, random_brains
from storm_pilot.pilots.deep_brain import DeepBrainPilot
from storm_pilot.senses.inputs import inputs_of
from storm_pilot.senses.lasers import SIGHTS, Sight
from storm_pilot.training.evolution import PARENTS, next_generation, size_of_change
from storm_pilot.training.ladder import Ladder
from storm_pilot.training.score import score_brains
from storm_pilot.world.course import TIGHTEST_GAP, WIDEST_GAP, build_course


@dataclass
class Settings:
    name: str
    seed: int = 1  # the same settings and seed always give the same run
    generations: int = 150
    brains: int = 500
    courses: int = 6  # how many courses every brain flies in each generation
    tightest: float = TIGHTEST_GAP  # metres. The training starts with wide gaps and works its way down to this
    wind: float = 0  # metres per second on average, at the end of the ladder
    cells: int = CELLS  # the size of the brain
    change: float = 1  # 2 changes the children twice as much
    sight: str = "normal"  # or "more" or "blindfold"
    show: bool = True  # save generations for the viewer
    processes: int = 8  # how many processor cores to use. Changes only the speed, not the result


def train(settings: Settings, after_generation: Callable[[dict], None] = lambda entry: None) -> np.ndarray:
    """Returns the best brain. after_generation gets the numbers of every generation as soon as it is done."""
    if (RUNS / settings.name).exists():
        raise SystemExit(f"runs/{settings.name} already exists. Choose another name, or delete it first.")
    random = np.random.default_rng(settings.seed)
    inputs = inputs_of(SIGHTS[settings.sight])
    brains = random_brains(settings.brains, random, inputs, settings.cells)
    ladder = Ladder(settings.tightest, settings.wind)
    history = []
    saving = []

    # Each process does small matrix multiplications. If numpy also split those up, they would slow each other down.
    os.environ["OPENBLAS_NUM_THREADS"] = "1"
    with ProcessPoolExecutor(settings.processes, multiprocessing.get_context("spawn")) as pool:
        for generation in range(1, settings.generations + 1):
            started = time.perf_counter()
            scores, finished = _score_in_parallel(pool, brains, ladder.next_courses(settings.courses, random), settings)

            best = np.argsort(-scores, kind="stable")[:PARENTS]
            history.append(
                {
                    "generation": generation,
                    "gap": round(ladder.gap, 2),
                    "wind": round(ladder.wind, 1),
                    "best": round(float(scores.max()), 2),
                    "middle": round(float(np.median(scores)), 2),
                    "best_finished": round(float(finished[best].mean()), 3),  # by the 40 parents
                }
            )
            print(_line(history[-1], time.perf_counter() - started), flush=True)

            if settings.show and is_shown(generation):
                saving.append(pool.submit(_save_for_viewer, settings, generation, brains))
            _write_progress(settings, history)
            update_list()
            after_generation(history[-1])
            ladder.climb(history[-1]["best_finished"])
            if generation < settings.generations:
                brains = next_generation(brains, scores, settings.change * size_of_change(generation), random)
        best_brain = _choose_best(pool, brains[best], settings)
        for job in saving:
            job.result()  # waits for it, and stops with its error if it had one
    np.save(RUNS / settings.name / "best.npy", best_brain)
    update_list()
    return best_brain


def load_best(name: str) -> tuple[BrainPilot | DeepBrainPilot, Sight]:
    """The best pilot of a finished training run, and the eyes it was trained with. It can fly any number of drones."""
    settings = json.loads((RUNS / name / "run.json").read_text(encoding="utf-8"))["settings"]
    sight = SIGHTS[settings.get("sight", "normal")]
    deep = RUNS / name / "best.npz"
    if deep.exists():
        return DeepBrainPilot.load(deep), sight
    return BrainPilot(np.load(RUNS / name / "best.npy")[None]), sight


def is_shown(generation: int) -> bool:
    """Which generations you can watch: 1, 2, 3, 5, 10, then every 10th, and later every 50th."""
    return generation in (1, 2, 3, 5) or (generation % 10 == 0 and generation <= 50) or generation % 50 == 0


def _score_in_parallel(pool, brains, courses, settings):
    """Splits the brains into groups, one job per group. More groups than processes, because some finish sooner."""
    groups = np.array_split(brains, settings.processes * 3)
    results = list(pool.map(score_brains, groups, repeat(courses), repeat(SIGHTS[settings.sight])))
    return np.concatenate([scores for scores, _ in results]), np.concatenate([finished for _, finished in results])


def _choose_best(pool, candidates, settings):
    """The last score came from only 6 courses, so its winner may just be lucky. This lets the best 40 fly 50 new ones,
    from the easiest to the hardest."""
    gaps, winds = np.linspace(WIDEST_GAP, settings.tightest, 50), np.linspace(0, settings.wind, 50)
    courses = [
        build_course(CHOOSING + number, float(gap), float(wind)) for number, (gap, wind) in enumerate(zip(gaps, winds))
    ]
    scores, _ = _score_in_parallel(pool, candidates, courses, settings)
    return candidates[scores.argmax()]


def _save_for_viewer(settings, generation, brains):
    """All generations fly the same course here, so you can compare them. Nobody ever trains on it."""
    course = build_course(SHOW, max(MEDIUM, settings.tightest), settings.wind)
    header, arrays = record(BrainPilot(brains), course, len(brains), SIGHTS[settings.sight])
    name = f"{settings.name}/generation-{generation:04}"
    save_flight(name, {"pilot": "brain", "generation": generation, **header}, arrays)


def _write_progress(settings, history):
    folder = RUNS / settings.name
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "run.json").write_text(json.dumps({"settings": asdict(settings), "history": history}), encoding="utf-8")


def _line(entry, seconds) -> str:
    return (
        f"generation {entry['generation']:3}: gaps {entry['gap']:.2f} m, wind {entry['wind']:4.1f} m/s, best {entry['best']:5.2f} rooms, "
        f"middle {entry['middle']:5.2f}, the best 40 finished {entry['best_finished']:4.0%}   ({seconds:.1f} s)"
    )
