"""Execution starts here: python -m storm_pilot <command>"""

import argparse

from storm_pilot.flights.fly import fly
from storm_pilot.flights.save import save_flight


def main() -> None:
    parser = argparse.ArgumentParser(prog="storm_pilot")
    commands = parser.add_subparsers(dest="command", required=True)
    fly_command = commands.add_parser("fly", help="fly one course and save the flight")
    fly_command.add_argument("--name", default="first", help="folder in runs/ for this flight")

    arguments = parser.parse_args()
    if arguments.command == "fly":
        print(f"Saved {save_flight(arguments.name, *fly())}")


if __name__ == "__main__":
    main()
