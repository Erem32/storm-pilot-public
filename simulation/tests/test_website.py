import json

from storm_pilot.flights.save import save_flight
from storm_pilot.website import STORY, copy_generations


def test_the_buttons_say_what_really_happened(tmp_path):
    for number in STORY:
        results = [{"ending": "finished"}] * number + [{"ending": "crashed"}] * 5
        save_flight(f"run/generation-{number:04}", {"results": results}, {}, tmp_path)

    buttons = copy_generations(tmp_path / "run", tmp_path / "data")
    assert [button["finished"] for button in buttons] == STORY
    assert json.loads((tmp_path / "data" / "generation-0001" / "flight.json").read_text(encoding="utf-8"))["results"]
