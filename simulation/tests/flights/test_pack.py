import gzip

import numpy as np
import pytest

from storm_pilot.flights.pack import STEPS, pack


def unpack(shape, step, packed):
    moments, drones, numbers = shape
    changes = np.frombuffer(gzip.decompress(packed), "<i2").reshape(numbers, drones, moments)
    return changes.cumsum(axis=2).transpose(2, 1, 0) * step


def test_a_packed_flight_is_almost_the_same_as_before():
    random = np.random.default_rng(0)
    position = random.uniform([0, -3, 0], [80, 3, 4], size=(50, 7, 3))
    [description], packed = pack({"position": position})
    again = unpack(description["shape"], description["step"], packed)
    assert np.abs(again - position).max() <= STEPS["position"] / 2 + 1e-9


def test_the_same_flight_always_gives_the_same_file():
    position = np.ones((5, 2, 3))
    assert pack({"position": position}) == pack({"position": position})


def test_numbers_that_dont_fit_are_refused():
    with pytest.raises(ValueError, match="too big"):
        pack({"position": np.full((2, 1, 3), 500.0)})
