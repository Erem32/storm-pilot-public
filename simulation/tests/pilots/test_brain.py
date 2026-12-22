import numpy as np
import pytest

from storm_pilot.pilots.brain import CELLS, FASTEST, BrainPilot, random_brains, think, weights_needed
from storm_pilot.senses.inputs import INPUTS


def test_the_brain_calculates_what_the_formula_says():
    """The same calculation again for one drone, written with plain loops."""
    random = np.random.default_rng(0)
    inputs, weights = random.normal(size=(1, INPUTS)), random.normal(size=(1, weights_needed()))
    w = list(weights[0])
    to_cells = [[w.pop(0) for _ in range(CELLS)] for _ in range(INPUTS)]
    cell_bias = [w.pop(0) for _ in range(CELLS)]
    to_wish = [[w.pop(0) for _ in range(3)] for _ in range(CELLS)]
    wish_bias = w

    cells = [np.tanh(sum(inputs[0][i] * to_cells[i][c] for i in range(INPUTS)) + cell_bias[c]) for c in range(CELLS)]
    wish = [np.tanh(sum(cells[c] * to_wish[c][o] for c in range(CELLS)) + wish_bias[o]) * FASTEST[o] for o in range(3)]

    real_cells, real_wish = think(inputs, weights)
    assert real_cells[0] == pytest.approx(cells)
    assert real_wish[0] == pytest.approx(wish)


def test_every_drone_uses_its_own_brain():
    pilot = BrainPilot(random_brains(3, np.random.default_rng(1)))
    inputs = np.ones((3, INPUTS), np.float32)
    together = pilot(inputs, np.array([0, 1, 2]))
    assert not np.allclose(together[0], together[1])
    # After drone 1 crashed, drone 2 moves up to the second row and must keep its brain.
    assert np.array_equal(pilot(inputs[:2], np.array([0, 2]))[1], together[2])
