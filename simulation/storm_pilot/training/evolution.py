"""Makes the next generation of brains out of the best ones. This is the whole learning."""

import numpy as np

PARENTS = 40  # the best brains, which may have children
UNCHANGED = 10  # the very best stay as they are, so nothing good gets lost


def next_generation(brains: np.ndarray, scores: np.ndarray, change: float, random: np.random.Generator) -> np.ndarray:
    """Each child is a copy of a random parent, with a small random number added to every weight."""
    best_first = np.argsort(-scores, kind="stable")
    parents = brains[best_first[:PARENTS]]
    children = parents[random.integers(PARENTS, size=len(brains) - UNCHANGED)]
    children = children + (random.normal(size=children.shape) * change).astype(np.float32)
    return np.concatenate([parents[:UNCHANGED], children])


def size_of_change(generation: int) -> float:
    """Big changes at the start to discover something, small ones later to improve it."""
    return 0.02 + 0.1 * np.exp(-generation / 60)
