import gzip
import json
import threading
from concurrent.futures import ThreadPoolExecutor

import numpy as np

from storm_pilot.flights.save import save_flight, update_list


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def test_a_saved_flight_can_be_read_again(tmp_path):
    position = np.arange(6).reshape(2, 1, 3)
    folder = save_flight("first", {"corridor": {"width": 6.0}}, {"position": position}, tmp_path)

    header = read(folder / "flight.json")
    assert header["corridor"] == {"width": 6.0}
    assert header["arrays"] == [{"name": "position", "shape": [2, 1, 3], "step": 0.01}]
    # x, y and z: the first moment in full (0, 1 and 2 metres), then the change of 3 metres, in steps of 1 cm.
    changes = np.frombuffer(gzip.decompress((folder / "flight.pack").read_bytes()), "<i2")
    assert changes.tolist() == [0, 300, 100, 300, 200, 300]


def test_every_flight_is_in_the_list(tmp_path):
    save_flight("first", {}, {}, tmp_path)
    save_flight("training/generation-1", {}, {}, tmp_path)
    update_list(tmp_path)
    assert sorted(read(tmp_path / "index.json")["flights"]) == ["first", "training/generation-1"]


def test_several_trainings_can_write_the_list_at_once(tmp_path):
    save_flight("first", {}, {}, tmp_path)
    with ThreadPoolExecutor(8) as together:
        list(together.map(update_list, [tmp_path] * 80))  # list() also raises what went wrong in there
    assert read(tmp_path / "index.json")["flights"] == ["first"]
    assert not list(tmp_path.glob("*.unfinished"))


def test_it_waits_while_somebody_reads_the_old_list(tmp_path):
    """Windows doesn't let you replace a file that is open. The viewer opens the list all the time."""
    update_list(tmp_path)
    save_flight("first", {}, {}, tmp_path)
    reader = (tmp_path / "index.json").open()
    threading.Timer(0.2, reader.close).start()
    update_list(tmp_path)
    assert read(tmp_path / "index.json")["flights"] == ["first"]
