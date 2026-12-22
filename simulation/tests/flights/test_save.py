import json

from storm_pilot.flights.save import save_flight


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def test_a_saved_flight_can_be_read_again(tmp_path):
    path = save_flight("first", {"corridor": {"width": 6.0}}, runs=tmp_path)
    assert read(path) == {"name": "first", "corridor": {"width": 6.0}}


def test_every_flight_is_in_the_list(tmp_path):
    save_flight("first", {}, runs=tmp_path)
    save_flight("training/generation-1", {}, runs=tmp_path)
    assert sorted(read(tmp_path / "index.json")["flights"]) == ["first", "training/generation-1"]
