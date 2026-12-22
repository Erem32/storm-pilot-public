"""Packs the numbers of a flight, so a browser can load it quickly. The file gets about 9 times smaller.

1. Round, for example positions to 1 cm. Nobody can see a smaller difference.
2. Keep only the change since the moment before. Most changes are small, and a wreck on the floor doesn't change at all.
3. Put similar numbers next to each other: first all moments of one drone, then all moments of the next one.
4. gzip shortens everything that repeats.

viewer/src/playback/unpack.ts does the same steps backwards.
"""

import gzip

import numpy as np

# One step is the smallest difference that is saved.
STEPS = {
    "position": 0.01,  # metres
    "rotation": 0.001,
    "lasers": 0.02,  # metres
    "feels": 0.02,  # metres, metres per second and degrees
    "air_push": 0.02,  # metres per second, every second
    "wish": 0.02,  # metres per second
    "cells": 0.01,
    "wind": 0.02,  # metres per second
}
BIGGEST = 16_000  # steps. Then even the change from -BIGGEST to BIGGEST fits into 16 bits


def pack(arrays: dict[str, np.ndarray]) -> tuple[list[dict], bytes]:
    """Takes arrays sorted as [moment, drone, number]. Returns a description of each array, and the packed numbers."""
    description = [{"name": name, "shape": array.shape, "step": STEPS[name]} for name, array in arrays.items()]
    numbers = b"".join(_changes(array, STEPS[name]).tobytes() for name, array in arrays.items())
    return description, gzip.compress(numbers, compresslevel=6, mtime=0)


def _changes(array: np.ndarray, step: float) -> np.ndarray:
    steps = np.rint(array / step).astype(np.int32)
    if np.abs(steps).max() > BIGGEST:
        raise ValueError(f"{np.abs(array).max()} is too big to be saved in steps of {step}")
    changes = np.diff(steps, axis=0, prepend=0)  # the first moment keeps its full value
    return changes.transpose(2, 1, 0).astype("<i2")  # sorted as [number, drone, moment]
