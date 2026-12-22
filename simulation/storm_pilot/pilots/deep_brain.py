"""The champion's brain: like brain.py, but with several layers of cells. Each layer works with the results of the one before.

There is only one such brain. All drones share it.
"""

from pathlib import Path

import numpy as np

from storm_pilot.pilots.brain import FASTEST


class DeepBrainPilot:
    def __init__(self, layers: list[tuple[np.ndarray, np.ndarray]]):
        """For every layer: its weights, sorted as [input, cell], and one bias per cell. The last layer is the wish."""
        self.layers = layers

    def __call__(self, inputs: np.ndarray, numbers: np.ndarray) -> np.ndarray:
        active, signal = [], inputs
        for weights, bias in self.layers:
            signal = np.tanh(signal @ weights + bias)
            active.append(signal)
        self.cells = np.concatenate(active[:-1], axis=1)
        return signal * FASTEST

    def count_cells(self, inputs: int) -> int:
        return sum(len(bias) for _, bias in self.layers[:-1])

    def save(self, file: Path) -> None:
        np.savez(file, *[array for layer in self.layers for array in layer])

    @staticmethod
    def load(file: Path) -> "DeepBrainPilot":
        with np.load(file) as arrays:
            numbers = [arrays[name] for name in arrays.files]
        return DeepBrainPilot(list(zip(numbers[::2], numbers[1::2])))
