"""Execution starts here: python -m storm_pilot <command>"""

import argparse

from storm_pilot.flights.fly import PILOTS, fly
from storm_pilot.flights.save import save_flight


def main() -> None:
    parser = argparse.ArgumentParser(prog="storm_pilot")
    commands = parser.add_subparsers(dest="command", required=True)
    fly_command = commands.add_parser("fly", help="fly one course and save the flight")
    fly_command.add_argument("--pilot", choices=PILOTS, default="straight")
    fly_command.add_argument("--name", help="folder in runs/ for this flight. Default: the pilot's name")

    arguments = parser.parse_args()
    if arguments.command == "fly":
        name = arguments.name or arguments.pilot
        print(f"Saved {save_flight(name, *fly(arguments.pilot))}")


if __name__ == "__main__":
    main()
