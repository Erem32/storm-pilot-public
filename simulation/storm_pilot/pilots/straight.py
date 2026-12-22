"""The simplest pilot: always straight ahead, whatever is in the way."""

import numpy as np


def straight_ahead(inputs: np.ndarray, numbers: np.ndarray) -> np.ndarray:
    """It gets the inputs like every pilot, and ignores them."""
    return np.tile(np.array([4, 0, 0], np.float32), (len(inputs), 1))
