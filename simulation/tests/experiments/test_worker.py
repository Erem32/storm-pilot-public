import pytest

from storm_pilot.experiments.queue import Experiment
from storm_pilot.experiments.questions import all_experiments
from storm_pilot.experiments.worker import run
from storm_pilot.training import run as training
from storm_pilot.training.run import Settings


def test_a_worker_trains_measures_and_reports(tmp_path, monkeypatch):
    monkeypatch.setattr(training, "RUNS", tmp_path)
    monkeypatch.setattr(training, "update_list", lambda: None)
    settings = Settings(name="small", generations=2, brains=50, courses=2, cells=4, show=False, processes=1)

    reports = []
    result = run(Experiment(1, settings), reports.append)
    assert [report["generation"] for report in reports[:2]] == [1, 2]
    assert set(result["finished"]) == {"easy", "medium", "tight"}
    assert len(result["brain"]) == (25 + 1) * 4 + (4 + 1) * 3


def test_every_run_differs_from_the_usual_one_in_one_setting():
    usual, *others = [vars(settings) for _, _, settings in all_experiments(seeds=[1])]
    for other in others:
        assert len([key for key in usual if usual[key] != other[key]]) == 1


@pytest.mark.parametrize("cells", [4, 16])
def test_other_brain_sizes_can_fly(cells):
    import numpy as np

    from storm_pilot.pilots.brain import random_brains, think

    active, wish = think(np.ones((3, 25), np.float32), random_brains(3, np.random.default_rng(0), cells=cells))
    assert active.shape == (3, cells) and wish.shape == (3, 3)
