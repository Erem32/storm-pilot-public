import numpy as np
import pytest

from storm_pilot import final
from storm_pilot.pilots.brain import BrainPilot, random_brains
from storm_pilot.senses.lasers import NORMAL


def test_the_final_table_can_only_be_made_once(tmp_path, monkeypatch):
    monkeypatch.setattr(final, "TABLE", tmp_path / "final" / "table.json")
    monkeypatch.setattr(final, "ProcessPoolExecutor", InThisProcess)
    monkeypatch.setattr(final, "COURSES", 4)
    monkeypatch.setattr(final, "FINAL", 0)  # not the real ones, not even here
    monkeypatch.setattr(final, "load_best", lambda run: (BrainPilot(random_brains(1, np.random.default_rng(0))), NORMAL))

    methods = {"rules": ["rules"], "evolution": ["a", "b"]}
    table = final.make_final_table(methods, processes=1)
    assert len(table["evolution"]["storm"]["tight"]) == 2
    assert len(table["rules"]["calm"]["easy"]) == 1
    with pytest.raises(SystemExit, match="only be used once"):
        final.make_final_table(methods, processes=1)


class InThisProcess:
    """Other processes wouldn't see what the test has replaced."""

    def __init__(self, processes):
        pass

    def __enter__(self):
        return self

    def __exit__(self, *error):
        pass

    map = staticmethod(map)
