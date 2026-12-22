import json

from storm_pilot.flights.save import save_flight
from storm_pilot.website import STORY, _by_run, copy_generations


def test_the_buttons_say_what_really_happened(tmp_path):
    for number in STORY:
        results = [{"ending": "finished"}] * number + [{"ending": "crashed"}] * 5
        save_flight(f"run/generation-{number:04}", {"results": results}, {}, tmp_path)

    buttons = copy_generations(tmp_path / "run", tmp_path / "data")
    assert [button["finished"] for button in buttons] == STORY
    assert json.loads((tmp_path / "data" / "generation-0001" / "flight.json").read_text(encoding="utf-8"))["results"]


def test_the_numbers_of_one_training_stay_together():
    winds = {"calm": {"easy": [1, 2], "medium": [3, 4], "tight": [5, 6]}, "storm": {"easy": [7, 8], "medium": [9, 10], "tight": [11, 12]}}
    table = _by_run({"evolution": winds})
    assert table["calm"]["evolution"] == [{"easy": 1, "medium": 3, "tight": 5}, {"easy": 2, "medium": 4, "tight": 6}]
    assert table["storm"]["evolution"][1] == {"easy": 8, "medium": 10, "tight": 12}
