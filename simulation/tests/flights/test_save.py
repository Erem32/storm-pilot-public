import json

from storm_pilot.flights.save import save_json


def test_a_saved_file_can_be_read_again(tmp_path):
    path = save_json("deep/folder/hello.json", {"written_at": "12:00:00"}, folder=tmp_path)
    assert json.loads(path.read_text(encoding="utf-8")) == {"written_at": "12:00:00"}
