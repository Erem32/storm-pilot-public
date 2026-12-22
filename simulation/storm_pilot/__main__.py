"""Execution starts here: python -m storm_pilot <command>"""

import argparse
from datetime import datetime

from storm_pilot.flights.save import save_json


def hello() -> None:
    path = save_json("hello.json", {"project": "Storm Pilot", "written_at": datetime.now().strftime("%H:%M:%S")})
    print(f"Wrote {path}")


def main() -> None:
    parser = argparse.ArgumentParser(prog="storm_pilot")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("hello", help="write a small file for the viewer")

    arguments = parser.parse_args()
    if arguments.command == "hello":
        hello()


if __name__ == "__main__":
    main()
