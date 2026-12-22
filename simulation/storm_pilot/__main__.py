"""Execution starts here: python -m storm_pilot <command>"""

import argparse

import numpy as np

from storm_pilot.flights.measure import EASY, MEDIUM, TIGHT, measure_pilot
from storm_pilot.flights.record import record
from storm_pilot.flights.save import save_flight, update_list
from storm_pilot.pilots.brain import BrainPilot, random_brains
from storm_pilot.pilots.rules import follow_rules
from storm_pilot.pilots.straight import straight_ahead
from storm_pilot.senses.lasers import NORMAL, SIGHTS
from storm_pilot.training.compare import compare_sights
from storm_pilot.training.run import Settings, load_best, train
from storm_pilot.website import publish
from storm_pilot.world.course import TIGHTEST_GAP, WIDEST_GAP, build_course

PILOTS = ["straight", "rules", "brain"]
BRAIN_HELP = "for --pilot brain: the name of a training run, or a number for a random brain"


def get_pilot(arguments, count: int):
    """Returns the pilot and the eyes it needs. count is the number of drones it will fly."""
    if arguments.pilot == "straight":
        return straight_ahead, NORMAL
    if arguments.pilot == "rules":
        return follow_rules, NORMAL
    if arguments.brain.isdigit():
        return BrainPilot(random_brains(count, np.random.default_rng(int(arguments.brain)))), NORMAL
    best, sight = load_best(arguments.brain)
    return BrainPilot(best[None], brain_of=np.zeros(count, int)), sight


def fly(arguments) -> None:
    course = build_course(arguments.seed, arguments.gap, arguments.wind)
    pilot, sight = get_pilot(arguments, arguments.count)
    header, arrays = record(pilot, course, arguments.count, sight)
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
    pilot, sight = get_pilot(arguments, arguments.courses)
    who = f"brain {arguments.brain}" if arguments.pilot == "brain" else arguments.pilot
    print(f"{who} in {arguments.wind:g} m/s wind, {arguments.courses} courses per line that nobody trained on:")
    for name, gap in [("easy", EASY), ("medium", MEDIUM), ("tight", TIGHT)]:
        score = measure_pilot(pilot, gap, arguments.courses, sight=sight, wind=arguments.wind)
        print(f"  {name:6} {gap} m gaps: {score.finished:4.0%} finished, {score.rooms:.1f} of 10 rooms on average")
        lost = sorted(score.lost_at.items(), key=lambda item: -item[1])
        print("         lost at: " + ", ".join(f"{kind} {part:.0%}" for kind, part in lost))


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
    command.add_argument("--wind", type=float, default=0, help="metres per second on average. 5 is a breeze, 10 a storm")
    command.add_argument("--gap", type=float, default=2.5, help=f"metres, {WIDEST_GAP} is easy, {TIGHTEST_GAP} is hard")
    command.add_argument("--name", help="folder in runs/ for this flight")
    command.set_defaults(run=fly)

    command = commands.add_parser("measure", help="count how often a pilot finishes")
    command.add_argument("--pilot", choices=PILOTS, default="rules")
    command.add_argument("--brain", default="first", help=BRAIN_HELP)
    command.add_argument("--wind", type=float, default=0, help="metres per second on average. 5 is a breeze, 10 a storm")
    command.add_argument("--courses", type=int, default=200)
    command.set_defaults(run=measure)

    command = commands.add_parser("train", help="let 500 brains learn")
    command.add_argument("name", help="folder in runs/ for this training run")
    command.add_argument("--generations", type=int, default=Settings.generations)
    command.add_argument("--seed", type=int, default=Settings.seed)
    command.add_argument("--wind", type=float, default=0, help="metres per second on average. 5 is a breeze, 10 a storm")
    command.add_argument("--tightest", type=float, default=Settings.tightest, help="metres, where the gaps stop shrinking")
    command.add_argument("--sight", choices=SIGHTS, default=Settings.sight)
    command.add_argument("--processes", type=int, default=Settings.processes)
    command.set_defaults(run=lambda arguments: train(_settings(arguments)))

    command = commands.add_parser("compare-sights", help="blindfold against 17 lasers against 29 lasers")
    command.add_argument("--seeds", type=int, default=5, help="how many training runs for each of them")
    command.add_argument("--generations", type=int, default=60)
    command.add_argument("--processes", type=int, default=Settings.processes)
    command.set_defaults(
        run=lambda arguments: compare_sights(arguments.seeds, arguments.generations, arguments.processes)
    )

    command = commands.add_parser("publish", help="copy a finished training run to the public page")
    command.add_argument("name")
    command.set_defaults(run=lambda arguments: publish(arguments.name))

    arguments = parser.parse_args()
    arguments.run(arguments)


if __name__ == "__main__":
    main()
