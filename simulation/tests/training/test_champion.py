import numpy as np
import pytest

torch = pytest.importorskip("torch", reason="PyTorch is only needed for the rival and the champion")

from storm_pilot.flights.measure import measure_pilot
from storm_pilot.training import champion, run
from storm_pilot.training.champion import ChampionSettings, Difficulty, train_champion

SMALL = ChampionSettings("small", rounds=2, drones=60, moments=8, courses=400, layers=(8, 6), device="cpu")


def test_a_finished_champion_can_fly_in_the_normal_world(tmp_path, monkeypatch):
    for module in (champion, run):
        monkeypatch.setattr(module, "RUNS", tmp_path)
    monkeypatch.setattr(champion, "update_list", lambda: None)
    trained = train_champion(SMALL)

    pilot, sight = run.load_best("small")
    assert sight.feels_air and len(sight.directions) == 93
    assert all(np.array_equal(a, b) for mine, saved in zip(trained.layers, pilot.layers) for a, b in zip(mine, saved))
    assert 0 <= measure_pilot(pilot, gap=3.2, courses=5, sight=sight, wind=10).finished <= 1


def test_it_gets_harder_only_when_the_drones_are_ready():
    difficulty = Difficulty(SMALL, np.random.default_rng(0))
    for _ in range(20):
        assert not difficulty.count(succeeded=1000, failed=3000)
    assert difficulty.level == 0

    steps = [difficulty.count(succeeded=3000, failed=1000) for _ in range(200)]
    assert difficulty.level == 1 and steps.count(True) == 13


def test_only_courses_up_to_the_level_are_chosen():
    difficulty = Difficulty(SMALL, np.random.default_rng(0))
    difficulty.level = 0.5
    likely, hardest = difficulty.likely()
    assert difficulty.hardness[likely > 0].max() <= 0.52
    assert difficulty.hardness[hardest].min() >= 0.38


def test_a_flight_counts_what_really_happened():
    """Two moments, two drones. The second one crashes at once, so what comes later belongs to its next flight."""
    rewards = [torch.tensor([1.0, -2.0]), torch.tensor([1.0, 5.0])]
    goes_on = [torch.tensor([1.0, 0.0]), torch.tensor([1.0, 1.0])]
    nothing = torch.zeros(2)
    better = champion._better_than_expected(rewards, [nothing, nothing], goes_on, nothing)
    assert better[:2].tolist() == pytest.approx([1 + champion.PATIENCE * champion.TRUST, -2])
    assert better[2:].tolist() == pytest.approx([1, 5])
