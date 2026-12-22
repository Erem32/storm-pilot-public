"""Execution starts here: python -m storm_pilot <command>"""

import argparse

from storm_pilot.flights.save import save_flight
from storm_pilot.world import corridor


def fly(name: str) -> None:
    path = save_flight(
        name,
        {
            "corridor": {
                "length": corridor.LENGTH,
                "width": corridor.WIDTH,
                "height": corridor.HEIGHT,
                "room_length": corridor.ROOM_LENGTH,
            }
        },
    )
    print(f"Saved {path}")


def main() -> None:
    parser = argparse.ArgumentParser(prog="storm_pilot")
    commands = parser.add_subparsers(dest="command", required=True)
    fly_command = commands.add_parser("fly", help="fly one course and save the flight")
    fly_command.add_argument("--name", default="first", help="folder in runs/ for this flight")

    arguments = parser.parse_args()
    if arguments.command == "fly":
        fly(arguments.name)


if __name__ == "__main__":
    main()
