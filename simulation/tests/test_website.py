import json

from storm_pilot.flights.save import save_flight
from storm_pilot.website import STORY, publish


def test_the_buttons_say_what_really_happened(tmp_path):
    for number in STORY:
        results = [{"ending": "finished"}] * number + [{"ending": "crashed"}] * 5
        save_flight(f"run/generation-{number:04}", {"results": results}, {}, tmp_path)

    publish("run", runs=tmp_path, data=tmp_path / "data")
    generations = json.loads((tmp_path / "data" / "results.json").read_text(encoding="utf-8"))["generations"]
    assert [generation["finished"] for generation in generations] == STORY
    assert all((tmp_path / "data" / generation["flight"] / "flight.pack").exists() for generation in generations)
