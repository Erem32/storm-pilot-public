"""The questions we want to answer, and the training runs that answer them.

Every run differs from the usual one in one setting only. Then we know what made the difference. Each one is repeated
with several seeds, because a single run may just be lucky.
"""

from dataclasses import replace

from storm_pilot.training.run import Settings

GENERATIONS = 60

ANSWERS = {
    ("the usual run", "8 cells, normal changes"): {},
    ("brain size", "4 cells"): {"cells": 4},
    ("brain size", "16 cells"): {"cells": 16},
    ("size of the changes", "half"): {"change": 0.5},
    ("size of the changes", "double"): {"change": 2},
}


def all_experiments(seeds, generations: int = GENERATIONS):
    """Every (question, answer, settings). All first seeds come first, so there is an early result for everything."""
    for seed in seeds:
        for (question, answer), different in ANSWERS.items():
            # They all have the same name, so the queue can see if two of them are really the same.
            settings = Settings(name="experiment", seed=seed, generations=generations, show=False, processes=1)
            yield question, answer, replace(settings, **different)
