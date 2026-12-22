"""The AI pilot: a very small neural network. It has 25 inputs, 8 cells in the middle and 3 outputs.

Every cell multiplies each input with a weight, adds everything up, and squeezes the sum to a number from -1 to 1. The
three outputs do the same with the 8 cells. Learning means finding good weights. Nothing else ever changes.
"""

import numpy as np

from storm_pilot.senses.inputs import INPUTS

CELLS = 8  # the usual number. Experiments can try others
OUTPUTS = 3
FASTEST = np.array([6, 4, 4], np.float32)  # metres per second forward, left and up


def weights_needed(inputs: int = INPUTS, cells: int = CELLS) -> int:
    """235 with 25 inputs and 8 cells. The + 1 is the bias: a number that a cell always adds."""
    return (inputs + 1) * cells + (cells + 1) * OUTPUTS


def cells_in(weights: np.ndarray, inputs: int) -> int:
    """How many cells a brain has follows from its number of weights. The same formula, solved for cells."""
    return (weights.shape[-1] - OUTPUTS) // (inputs + 1 + OUTPUTS)


def think(inputs: np.ndarray, weights: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """One row per drone in both arrays. Returns how active the cells are, and the wish."""
    drones, size = inputs.shape
    count = cells_in(weights, size)
    to_cells, cell_bias, to_wish, wish_bias = np.split(
        weights, [size * count, (size + 1) * count, (size + 1) * count + count * OUTPUTS], axis=1
    )
    # Each drone has its own brain, so this is one small matrix multiplication per drone.
    cells = np.tanh((inputs[:, None] @ to_cells.reshape(drones, size, count))[:, 0] + cell_bias)
    wish = np.tanh((cells[:, None] @ to_wish.reshape(drones, count, OUTPUTS))[:, 0] + wish_bias)
    return cells, wish * FASTEST


def random_brains(count: int, random: np.random.Generator, inputs: int = INPUTS, cells: int = CELLS) -> np.ndarray:
    """One brain per row. Small random weights, so no brain is extreme at the start."""
    return (random.normal(size=(count, weights_needed(inputs, cells))) * 0.2).astype(np.float32)


class BrainPilot:
    """Lets drones fly with brains. Drone 0 gets brain 0 and so on, or brain_of says who gets which.

    A single brain sits in all drones.
    """

    def __init__(self, brains: np.ndarray, brain_of: np.ndarray | None = None):
        self.brains = brains
        self.brain_of = brain_of

    def __call__(self, inputs: np.ndarray, numbers: np.ndarray) -> np.ndarray:
        if len(self.brains) == 1:
            which = np.zeros(len(numbers), int)
        else:
            which = numbers if self.brain_of is None else self.brain_of[numbers]
        self.cells, wish = think(inputs, self.brains[which])
        return wish

    def count_cells(self, inputs: int) -> int:
        return cells_in(self.brains, inputs)
