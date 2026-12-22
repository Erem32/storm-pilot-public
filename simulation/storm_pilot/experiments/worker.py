"""A worker takes experiments from the queue until there are none left. On Kubernetes, many of them run at once."""

import signal
import time
from dataclasses import replace

import numpy as np
from prometheus_client import Counter, Gauge

from storm_pilot.experiments.queue import Experiment, Lost, Queue
from storm_pilot.flights.measure import EASY, MEDIUM, TIGHT, measure_pilot
from storm_pilot.pilots.brain import BrainPilot
from storm_pilot.senses.lasers import SIGHTS
from storm_pilot.training.run import train

COURSES = 200
LOOK_AGAIN = 10  # seconds, when the queue is empty

GENERATION = Gauge("storm_pilot_generation", "Newest generation of the experiment that runs here")
FINISHED = Gauge("storm_pilot_best_finished", "Part of the courses that the best 40 drones finished, 0 to 1")
GAP = Gauge("storm_pilot_gap_metres", "How far the difficulty ladder is")
GENERATIONS = Counter("storm_pilot_generations", "Generations since this worker started")
EXPERIMENTS = Counter("storm_pilot_experiments", "Experiments since this worker started", ["ending"])


class Stopped(BaseException):
    """Kubernetes asks a worker to stop before it removes it. BaseException, so no other code catches it by accident."""


def work(queue: Queue, worker: str, forever: bool = False) -> None:
    signal.signal(signal.SIGTERM, _stop)
    while True:
        experiment = queue.take(worker)
        if experiment:
            _do(queue, worker, experiment)
        elif forever:
            time.sleep(LOOK_AGAIN)
        else:
            return


def _do(queue: Queue, worker: str, experiment: Experiment) -> None:
    print(f"{worker} starts experiment {experiment.id}", flush=True)
    try:
        queue.finish(experiment.id, worker, run(experiment, lambda numbers: queue.report(experiment.id, worker, numbers)))
        EXPERIMENTS.labels("done").inc()
    except Lost as lost:
        print(lost, flush=True)
        EXPERIMENTS.labels("lost").inc()
    except Stopped:
        queue.give_back(experiment.id, worker)
        raise SystemExit(f"{worker} was asked to stop and gave experiment {experiment.id} back") from None
    except Exception as error:  # whatever is wrong with this experiment, the next one may be fine
        queue.fail(experiment.id, worker, repr(error))
        EXPERIMENTS.labels("failed").inc()


def run(experiment: Experiment, report) -> dict:
    """Trains, then measures the best brain on courses it has never seen."""

    def after_generation(entry: dict) -> None:
        report(entry)
        GENERATION.set(entry["generation"])
        FINISHED.set(entry["best_finished"])
        GAP.set(entry["gap"])
        GENERATIONS.inc()

    started = time.perf_counter()
    # Every try writes into its own folder, because a training never overwrites an older one.
    name = f"experiments/{experiment.id}-{time.time_ns()}"
    settings = replace(experiment.settings, name=name)
    best = train(settings, after_generation)
    trained = time.perf_counter() - started

    pilot = BrainPilot(best[None], brain_of=np.zeros(COURSES, int))
    finished = {}
    for difficulty, gap in [("easy", EASY), ("medium", MEDIUM), ("tight", TIGHT)]:
        score = measure_pilot(pilot, gap, COURSES, sight=SIGHTS[settings.sight], wind=settings.wind)
        finished[difficulty] = score.finished
        report({"generation": settings.generations, "measured": difficulty})
    return {"finished": finished, "seconds": round(trained), "brain": best.tolist()}


def _stop(signal_number, frame):
    raise Stopped
