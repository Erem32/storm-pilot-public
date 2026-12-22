"""Execution starts here: python -m storm_pilot <command>"""

import argparse

import numpy as np

from storm_pilot.flights.measure import EASY, MEDIUM, TIGHT, measure_pilot
from storm_pilot.flights.record import record
from storm_pilot.flights.save import RUNS, save_flight, update_list
from storm_pilot.pilots.brain import BrainPilot, random_brains
from storm_pilot.pilots.rules import follow_rules
from storm_pilot.pilots.straight import straight_ahead
from storm_pilot.training.run import Settings, train
from storm_pilot.world.course import TIGHTEST_GAP, WIDEST_GAP, build_course

PILOTS = ["straight", "rules", "brain"]
BRAIN_HELP = "for --pilot brain: the name of a training run, or a number for a random brain"


def get_pilot(arguments):
    if arguments.pilot == "straight":
        return straight_ahead
    if arguments.pilot == "rules":
        return follow_rules
    if arguments.brain.isdigit():
        return BrainPilot(random_brains(arguments.count, np.random.default_rng(int(arguments.brain))))
    best = np.load(RUNS / arguments.brain / "best.npy")
    return BrainPilot(best[None], brain_of=np.zeros(arguments.courses if "courses" in arguments else 1, int))


def fly(arguments) -> None:
    course = build_course(arguments.seed, arguments.gap)
    header, arrays = record(get_pilot(arguments), course, arguments.count)
    who = f"brain-{arguments.brain}" if arguments.pilot == "brain" else arguments.pilot
    name = arguments.name or f"{who}-{arguments.seed}"
    folder = save_flight(name, {"pilot": arguments.pilot, **header}, arrays)
    update_list()

    for drone in header["watched"]:
        result = header["results"][drone["number"]]
        seconds = result["moment"] / header["moments_per_second"]
        where = f" into: {result['into']}, room {result['room']}" if "into" in result else ""
        print(f"{drone['label']}: {result['ending']} after {seconds:.1f} s and {result['metres']} m{where}")
    print(f"Saved {folder}")


def measure(arguments) -> None:
    who = f"brain {arguments.brain}" if arguments.pilot == "brain" else arguments.pilot
    print(f"{who} on {arguments.courses} courses per line that nobody trained on:")
    for name, gap in [("easy", EASY), ("medium", MEDIUM), ("tight", TIGHT)]:
        score = measure_pilot(get_pilot(arguments), gap, arguments.courses)
        print(f"  {name:6} {gap} m gaps: {score.finished:4.0%} finished, {score.rooms:.1f} of 10 rooms on average")


def _settings(arguments) -> Settings:
    return Settings(**{name: value for name, value in vars(arguments).items() if name != "run"})


def main() -> None:
    parser = argparse.ArgumentParser(prog="storm_pilot")
    commands = parser.add_subparsers(required=True)

    command = commands.add_parser("fly", help="fly one course and save the flight")
    command.add_argument("--pilot", choices=PILOTS, default="straight")
    command.add_argument("--brain", default="1", help=BRAIN_HELP)
    command.add_argument("--count", type=int, default=1, help="how many drones, for --pilot brain")
    command.add_argument("--seed", type=int, default=1, help="the same seed always gives the same course")
    command.add_argument("--gap", type=float, default=2.5, help=f"metres, {WIDEST_GAP} is easy, {TIGHTEST_GAP} is hard")
    command.add_argument("--name", help="folder in runs/ for this flight")
    command.set_defaults(run=fly)

    command = commands.add_parser("measure", help="count how often a pilot finishes")
    command.add_argument("--pilot", choices=PILOTS, default="rules")
    command.add_argument("--brain", default="first", help=BRAIN_HELP)
    command.add_argument("--courses", type=int, default=200)
    command.set_defaults(run=measure)

    command = commands.add_parser("train", help="let 500 brains learn")
    command.add_argument("name", help="folder in runs/ for this training run")
    command.add_argument("--generations", type=int, default=Settings.generations)
    command.add_argument("--seed", type=int, default=Settings.seed)
    command.add_argument("--tightest", type=float, default=Settings.tightest, help="metres, where the gaps stop shrinking")
    command.add_argument("--processes", type=int, default=Settings.processes)
    command.set_defaults(run=lambda arguments: train(_settings(arguments)))

    arguments = parser.parse_args()
    arguments.run(arguments)


if __name__ == "__main__":
    main()
