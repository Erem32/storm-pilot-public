import json

import numpy as np

from storm_pilot.flights.save import save_flight, update_list


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def test_a_saved_flight_can_be_read_again(tmp_path):
    position, rotation = np.arange(6).reshape(2, 1, 3), np.arange(8).reshape(2, 1, 4)
    folder = save_flight("first", {"corridor": {"width": 6.0}}, {"position": position, "rotation": rotation}, tmp_path)

    header = read(folder / "flight.json")
    assert header["corridor"] == {"width": 6.0}
    assert header["arrays"] == [{"name": "position", "shape": [2, 1, 3]}, {"name": "rotation", "shape": [2, 1, 4]}]
    numbers = np.fromfile(folder / "flight.bin", "<f4")
    assert np.array_equal(numbers, [*range(6), *range(8)])


def test_every_flight_is_in_the_list(tmp_path):
    save_flight("first", {}, {}, tmp_path)
    save_flight("training/generation-1", {}, {}, tmp_path)
    update_list(tmp_path)
    assert sorted(read(tmp_path / "index.json")["flights"]) == ["first", "training/generation-1"]
