import numpy as np

from storm_pilot.pilots.brain import CELLS, BrainPilot, random_brains
from storm_pilot.pilots.deep_brain import DeepBrainPilot
from storm_pilot.senses.inputs import INPUTS


def test_with_one_layer_it_is_the_same_as_the_small_brain():
    weights = random_brains(1, np.random.default_rng(0))
    to_cells, cell_bias, to_wish, wish_bias = np.split(
        weights[0], [INPUTS * CELLS, (INPUTS + 1) * CELLS, (INPUTS + 1) * CELLS + CELLS * 3]
    )
    deep = DeepBrainPilot([(to_cells.reshape(INPUTS, CELLS), cell_bias), (to_wish.reshape(CELLS, 3), wish_bias)])
    small = BrainPilot(weights)
    inputs = np.random.default_rng(1).normal(size=(5, INPUTS)).astype(np.float32)
    numbers = np.arange(5)

    assert np.allclose(deep(inputs, numbers), small(inputs, numbers), atol=1e-6)
    assert np.allclose(deep.cells, small.cells, atol=1e-6)
    assert deep.count_cells(INPUTS) == small.count_cells(INPUTS) == CELLS


def test_a_saved_brain_flies_the_same(tmp_path):
    random = np.random.default_rng(2)
    sizes = [INPUTS, 6, 4, 3]
    layers = [(random.normal(size=(a, b)), random.normal(size=b)) for a, b in zip(sizes, sizes[1:])]
    pilot = DeepBrainPilot(layers)
    pilot.save(tmp_path / "best.npz")
    inputs = random.normal(size=(2, INPUTS))
    assert np.array_equal(DeepBrainPilot.load(tmp_path / "best.npz")(inputs, np.arange(2)), pilot(inputs, np.arange(2)))
    assert pilot.count_cells(INPUTS) == 10
