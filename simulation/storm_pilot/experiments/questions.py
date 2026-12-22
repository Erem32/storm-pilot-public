"""The questions we want to answer, and the training runs that answer them.

Every answer is tried with several seeds, because a single run may just be lucky. Between two answers to the same question,
only one setting is different.
"""

from storm_pilot.training.run import Settings

SEEDS = range(1, 6)
GENERATIONS = 60

QUESTIONS = {
    "brain size": {"4 cells": {"cells": 4}, "8 cells": {"cells": 8}, "16 cells": {"cells": 16}},
    "size of the changes": {"half": {"change": 0.5}, "normal": {"change": 1}, "double": {"change": 2}},
}


def all_experiments(seeds=SEEDS, generations: int = GENERATIONS):
    """Every (question, answer, settings). All first seeds come first, so there is an early result for everything."""
    for seed in seeds:
        for question, answers in QUESTIONS.items():
            for answer, different in answers.items():
                name = f"{question}, {answer}, {seed}"
                yield question, answer, Settings(
                    name=name, seed=seed, generations=generations, show=False, processes=1, **different
                )
