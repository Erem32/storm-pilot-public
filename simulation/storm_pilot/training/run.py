"""One training run: fly, score, make the next generation, repeat. Everything it learns goes into runs/<name>/."""

import json
import multiprocessing
import os
import time
from dataclasses import asdict, dataclass

import numpy as np

from storm_pilot.flights.measure import CHOOSING, SHOW, TRAINING
from storm_pilot.flights.record import record
from storm_pilot.flights.save import RUNS, save_flight, update_list
from storm_pilot.pilots.brain import BrainPilot, random_brains
from storm_pilot.training.evolution import PARENTS, next_generation, size_of_change
from storm_pilot.training.score import score_brains
from storm_pilot.world.course import build_course


@dataclass
class Settings:
    name: str
    seed: int = 1  # the same settings and seed always give the same run
    generations: int = 30
    brains: int = 500
    courses: int = 6  # how many courses every brain flies in each generation
    gap: float = 3.2
    processes: int = 8  # how many processor cores to use. Changes only the speed, not the result


def train(settings: Settings) -> np.ndarray:
    """Returns the best brain."""
    if (RUNS / settings.name).exists():
        raise SystemExit(f"runs/{settings.name} already exists. Choose another name, or delete it first.")
    random = np.random.default_rng(settings.seed)
    brains = random_brains(settings.brains, random)
    history = []
    saving = []

    # Each process does small matrix multiplications. If numpy also split those up, they would slow each other down.
    os.environ["OPENBLAS_NUM_THREADS"] = "1"
    with multiprocessing.get_context("spawn").Pool(settings.processes) as pool:
        for generation in range(1, settings.generations + 1):
            started = time.perf_counter()
            courses = [build_course(TRAINING + int(seed), settings.gap) for seed in random.integers(900_000, size=settings.courses)]
            scores, finished = _score_in_parallel(pool, brains, courses, settings.processes)

            best = np.argsort(-scores, kind="stable")[:PARENTS]
            history.append(
                {
                    "generation": generation,
                    "best": round(float(scores.max()), 2),
                    "middle": round(float(np.median(scores)), 2),
                    "best_finished": round(float(finished[best].mean()), 3),  # by the 40 parents
                }
            )
            print(_line(history[-1], time.perf_counter() - started), flush=True)

            if is_shown(generation):
                saving.append(pool.apply_async(_save_for_viewer, (settings, generation, brains)))
            _write_progress(settings, history)
            update_list()
            if generation < settings.generations:
                brains = next_generation(brains, scores, size_of_change(generation), random)
        for job in saving:
            job.get()  # waits for it, and shows its error if it had one
        best_brain = _choose_best(pool, brains[np.argsort(-scores, kind="stable")[:PARENTS]], settings)
    np.save(RUNS / settings.name / "best.npy", best_brain)
    update_list()
    return best_brain


def is_shown(generation: int) -> bool:
    """Which generations you can watch: 1, 2, 3, 5, 10, then every 10th, and later every 50th."""
    return generation in (1, 2, 3, 5) or (generation % 10 == 0 and generation <= 50) or generation % 50 == 0


def _score_in_parallel(pool, brains, courses, processes):
    """Splits the brains into groups, one job per group. More groups than processes, because some finish sooner."""
    jobs = [(group, courses) for group in np.array_split(brains, processes * 3)]
    results = pool.starmap(score_brains, jobs, chunksize=1)
    return np.concatenate([scores for scores, _ in results]), np.concatenate([finished for _, finished in results])


def _choose_best(pool, candidates, settings):
    """The last score came from only 6 courses, so its winner may just be lucky. This lets the best 40 fly 50 new ones."""
    courses = [build_course(CHOOSING + number, settings.gap) for number in range(50)]
    scores, _ = _score_in_parallel(pool, candidates, courses, settings.processes)
    return candidates[scores.argmax()]


def _save_for_viewer(settings, generation, brains):
    """All generations fly the same course here, so you can compare them. Nobody ever trains on it."""
    course = build_course(SHOW, settings.gap)
    header, arrays = record(BrainPilot(brains), course, len(brains))
    name = f"{settings.name}/generation-{generation:04}"
    save_flight(name, {"pilot": "brain", "generation": generation, **header}, arrays)


def _write_progress(settings, history):
    folder = RUNS / settings.name
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "run.json").write_text(json.dumps({"settings": asdict(settings), "history": history}), encoding="utf-8")


def _line(entry, seconds) -> str:
    return (
        f"generation {entry['generation']:3}: best {entry['best']:5.2f} rooms, middle {entry['middle']:5.2f}, "
        f"the best 40 finished {entry['best_finished']:4.0%}   ({seconds:.1f} s)"
    )
