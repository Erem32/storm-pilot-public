"""The simplest pilot: always straight ahead, whatever is in the way."""

import numpy as np


def straight_ahead(count: int) -> np.ndarray:
    """The wish of every drone: metres per second forward, left and up."""
    return np.tile(np.array([4, 0, 0], np.float32), (count, 1))


def motors_off(count: int) -> None:
    """No wish at all: the drone just falls."""
    return None
