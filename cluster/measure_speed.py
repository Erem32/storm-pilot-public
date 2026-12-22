"""How much faster are more workers? And what does Kubernetes cost?

    python cluster/measure_speed.py

Every worker gets one short training, so ten workers do ten times the work of one. The cluster and plain Python programs
do exactly the same work. Run it when nothing else uses the PC.
"""

import json
import os
import subprocess
import tempfile
import time
from pathlib import Path

from cluster import PROJECT, kubectl

WORKERS = [1, 5, 10, 15]
GENERATIONS = 10
FIRST_SEED = 1000  # far away from the seeds of the real experiments
PYTHON = PROJECT / "simulation" / ".venv" / "Scripts" / "python.exe"
RESULT = PROJECT / "runs" / "speed.json"

ADD = """
from storm_pilot.experiments.queue import Queue
from storm_pilot.experiments.questions import all_experiments
queue = Queue()
for seed in range({first}, {first} + {workers}):
    queue.add("speed", "{workers} workers", next(all_experiments([seed], {generations}))[2])
"""

PLAIN = """
import sys
import time
from storm_pilot.experiments.queue import Experiment
from storm_pilot.experiments.questions import all_experiments
from storm_pilot.experiments.worker import run
if __name__ == "__main__":
    seed, generations = map(int, sys.argv[1:])
    started = time.time()
    run(Experiment(0, next(all_experiments([seed], generations))[2]), lambda numbers: None)
    print(started, time.time())
"""


def in_the_cluster(workers: int) -> float:
    """Seconds from the first start to the last result."""
    set_workers(0)
    kubectl("wait", "--for=delete", "pod", "-l", "app=worker", "--timeout=150s", quiet=True, check=False)
    add = ADD.format(first=first_seed(workers), workers=workers, generations=GENERATIONS)
    kubectl("exec", "deployment/scoreboard", "--", "python", "-c", add)
    set_workers(workers)
    mine = f"question = 'speed' AND answer = '{workers} workers'"
    while int(sql(f"SELECT count(*) FROM experiments WHERE {mine} AND status = 'done'")) < workers:
        time.sleep(1)
    return float(sql(f"SELECT extract(epoch FROM max(ended) - min(started)) FROM experiments WHERE {mine}"))


def without_kubernetes(workers: int) -> float:
    """The same: seconds from the first start to the last result."""
    seeds = range(first_seed(workers), first_seed(workers) + workers)
    with tempfile.TemporaryDirectory() as folder:
        programs = [
            subprocess.Popen(
                [PYTHON, "-c", PLAIN, str(seed), str(GENERATIONS)],
                stdout=subprocess.PIPE,
                text=True,
                # Like a worker in the cluster, each program starts with an empty folder.
                env={**os.environ, "STORM_PILOT_RUNS": str(Path(folder) / str(seed))},
            )
            for seed in seeds
        ]
        outputs = [program.communicate()[0] for program in programs]
    if any(program.returncode for program in programs):
        raise SystemExit("A plain Python program failed, so there is nothing to compare. Its error is above.")
    times = [tuple(map(float, output.splitlines()[-1].split())) for output in outputs]
    return max(ended for _, ended in times) - min(started for started, _ in times)


def first_seed(workers: int) -> int:
    """The same for the cluster and plain Python, so both do exactly the same trainings."""
    return FIRST_SEED + 100 * workers


def set_workers(count: int) -> None:
    kubectl("scale", "deployment", "workers", f"--replicas={count}", quiet=True)


def sql(question: str) -> str:
    answer = kubectl("exec", "database-0", "--", "psql", "-U", "storm", "-At", "-c", question, quiet=True)
    return answer.stdout.strip()


def main() -> None:
    sql("DELETE FROM experiments WHERE question = 'speed'")
    try:
        results = measure()
    finally:  # leave the cluster as it was, also after an error
        sql("DELETE FROM experiments WHERE question = 'speed'")
        set_workers(5)
    RESULT.write_text(json.dumps(results, indent=1), encoding="utf-8")


def measure() -> list[dict]:
    results = []
    for workers in WORKERS:
        cluster, plain = in_the_cluster(workers), without_kubernetes(workers)
        per_minute = {"cluster": workers * GENERATIONS * 60 / cluster, "plain": workers * GENERATIONS * 60 / plain}
        results.append({"workers": workers, "seconds": {"cluster": cluster, "plain": plain}, "per_minute": per_minute})
        print(
            f"{workers:3} workers: {per_minute['cluster']:5.1f} generations per minute in the cluster, "
            f"{per_minute['plain']:5.1f} with plain Python",
            flush=True,
        )
    return results


if __name__ == "__main__":
    main()
