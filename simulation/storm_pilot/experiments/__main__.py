"""Commands for experiments: python -m storm_pilot.experiments --help. The database address is in DATABASE_URL."""

import argparse
import os
import socket
import time

import numpy as np
from prometheus_client import start_http_server

from storm_pilot.experiments.questions import GENERATIONS, all_experiments
from storm_pilot.experiments.queue import Queue

METRICS_PORT = 8000


def add(queue: Queue, arguments) -> None:
    experiments = all_experiments(range(1, arguments.seeds + 1), arguments.generations)
    added = sum(queue.add(*experiment) for experiment in experiments)
    print(f"Added {added} experiments. Now: {queue.count()}")


def work(queue: Queue, arguments) -> None:
    from storm_pilot.experiments.worker import work

    start_http_server(METRICS_PORT)
    work(queue, worker=os.environ.get("WORKER_NAME", socket.gethostname()), forever=arguments.forever)


def metrics(queue: Queue, arguments) -> None:
    """Tells Prometheus how long the queue is. One of these is enough, however many workers there are."""
    from prometheus_client import Gauge

    length = Gauge("storm_pilot_queue", "Experiments in the queue", ["status"])
    start_http_server(METRICS_PORT)
    while True:
        for status, count in queue.count().items():
            length.labels(status).set(count)
        time.sleep(5)


def table(queue: Queue, arguments) -> None:
    """For every answer: the middle result of all seeds, with the worst and the best one behind it."""
    answers: dict[tuple[str, str], list[dict]] = {}
    for row in queue.results():
        answers.setdefault((row["question"], row["answer"]), []).append(row["result"]["finished"])
    print(f"{'':32}{'runs':>5}" + "".join(f"{gap:>22}" for gap in ("easy", "medium", "tight")))
    for (question, answer), runs in sorted(answers.items()):
        cells = []
        for gap in ("easy", "medium", "tight"):
            numbers = [run[gap] for run in runs]
            cells.append(f"{np.median(numbers):.0%} ({min(numbers):.0%} to {max(numbers):.0%})")
        print(f"{question + ': ' + answer:32}{len(runs):5}" + "".join(f"{cell:>22}" for cell in cells))
    print(queue.count())


def main() -> None:
    parser = argparse.ArgumentParser(prog="python -m storm_pilot.experiments", description=__doc__)
    commands = parser.add_subparsers(required=True)
    command = commands.add_parser("add", help="put all experiments into the queue")
    command.add_argument("--seeds", type=int, default=5)
    command.add_argument("--generations", type=int, default=GENERATIONS)
    command.set_defaults(run=add)
    command = commands.add_parser("work", help="take experiments until the queue is empty")
    command.add_argument("--forever", action="store_true", help="wait for new ones instead of stopping")
    command.set_defaults(run=work)
    commands.add_parser("metrics", help="tell Prometheus about the queue").set_defaults(run=metrics)
    commands.add_parser("table", help="show the results so far").set_defaults(run=table)

    arguments = parser.parse_args()
    arguments.run(Queue(), arguments)


if __name__ == "__main__":
    main()
