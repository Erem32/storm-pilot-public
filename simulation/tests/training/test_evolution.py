import numpy as np

from storm_pilot.pilots.brain import random_brains
from storm_pilot.training.evolution import PARENTS, UNCHANGED, next_generation


def test_the_best_survive_and_only_the_best_have_children():
    random = np.random.default_rng(0)
    brains = random_brains(100, random)
    scores = np.arange(100)  # brain 99 is the best
    new = next_generation(brains, scores, change=0.001, random=random)

    assert new.shape == brains.shape
    assert np.array_equal(new[:UNCHANGED], brains[::-1][:UNCHANGED])
    for child in new[UNCHANGED:]:
        closest_old_brain = np.abs(brains - child).sum(axis=1).argmin()
        assert closest_old_brain >= 100 - PARENTS


def test_it_finds_a_hidden_target():
    """Evolution on a toy problem without drones: get as close as possible to 235 secret numbers."""
    random = np.random.default_rng(1)
    target = random.normal(size=235) * 0.3
    brains = random_brains(200, random)

    def distance(brains):
        return np.abs(brains - target).mean(axis=1)

    at_the_start = distance(brains).min()
    for _ in range(150):
        brains = next_generation(brains, -distance(brains), 0.03, random)
    assert distance(brains).min() < at_the_start / 2
