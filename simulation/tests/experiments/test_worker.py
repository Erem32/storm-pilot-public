import pytest

from storm_pilot.experiments.queue import Experiment
from storm_pilot.experiments.questions import QUESTIONS, all_experiments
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


def test_only_one_setting_is_different_between_two_answers():
    experiments = list(all_experiments(seeds=[1]))
    assert len(experiments) == sum(map(len, QUESTIONS.values()))
    for question in QUESTIONS:
        settings = [vars(one) for name, _, one in experiments if name == question]
        different = {key for key in settings[0] if len({str(one[key]) for one in settings}) > 1}
        assert len(different - {"name"}) == 1


@pytest.mark.parametrize("cells", [4, 16])
def test_other_brain_sizes_can_fly(cells):
    import numpy as np

    from storm_pilot.pilots.brain import random_brains, think

    active, wish = think(np.ones((3, 25), np.float32), random_brains(3, np.random.default_rng(0), cells=cells))
    assert active.shape == (3, cells) and wish.shape == (3, 3)
