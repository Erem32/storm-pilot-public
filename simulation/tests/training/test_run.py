import numpy as np
import pytest

from storm_pilot.training import run
from storm_pilot.training.run import Settings, load_best, train


@pytest.fixture
def small(tmp_path, monkeypatch):
    """A tiny training in an empty folder."""
    monkeypatch.setattr(run, "RUNS", tmp_path)
    monkeypatch.setattr(run, "update_list", lambda: None)
    return lambda name, processes: train(
        Settings(name=name, generations=2, brains=60, courses=2, show=False, processes=processes)
    )


def test_the_number_of_processes_doesnt_change_the_result(small):
    assert np.array_equal(small("one", processes=1), small("three", processes=3))
    pilot, _ = load_best("one")
    assert pilot.brains.shape == (1, 235)


def test_it_never_overwrites_an_older_run(small):
    small("same-name", processes=1)
    with pytest.raises(SystemExit):
        small("same-name", processes=1)
