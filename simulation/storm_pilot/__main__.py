"""Execution starts here: python -m storm_pilot <command>"""

import argparse

from storm_pilot.flights.record import record
from storm_pilot.flights.save import save_flight
from storm_pilot.pilots.straight import straight_ahead
from storm_pilot.world.course import TIGHTEST_GAP, WIDEST_GAP, build_course

PILOTS = {"straight": straight_ahead}


def fly(arguments) -> None:
    course = build_course(arguments.seed, arguments.gap)
    header, arrays = record(PILOTS[arguments.pilot], course)
    name = arguments.name or f"{arguments.pilot}-{arguments.seed}"
    folder = save_flight(name, {"pilot": arguments.pilot, **header}, arrays)

    result = header["results"][0]
    seconds = result["moment"] / header["moments_per_second"]
    where = f" into: {result['into']}, room {result['room']}" if "into" in result else ""
    print(f"{result['ending']} after {seconds:.1f} s and {result['metres']} m{where}")
    print(f"Saved {folder}")


def main() -> None:
    parser = argparse.ArgumentParser(prog="storm_pilot")
    commands = parser.add_subparsers(required=True)

    command = commands.add_parser("fly", help="fly one course and save the flight")
    command.add_argument("--pilot", choices=PILOTS, default="straight")
    command.add_argument("--seed", type=int, default=1, help="the same seed always gives the same course")
    command.add_argument("--gap", type=float, default=2.5, help=f"metres, {WIDEST_GAP} is easy, {TIGHTEST_GAP} is hard")
    command.add_argument("--name", help="folder in runs/ for this flight")
    command.set_defaults(run=fly)

    arguments = parser.parse_args()
    arguments.run(arguments)


if __name__ == "__main__":
    main()
