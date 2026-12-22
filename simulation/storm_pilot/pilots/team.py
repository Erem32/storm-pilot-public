"""Lets different pilots fly in the same course at the same time. Drone 0 gets the first pilot, drone 1 the second."""

import numpy as np

from storm_pilot.pilots.brain import BrainPilot, cells_in


class Team:
    def __init__(self, pilots: list):
        self.pilots = pilots
        self.brains = np.concatenate([pilot.brains for pilot in pilots if isinstance(pilot, BrainPilot)])

    def __call__(self, inputs: np.ndarray, numbers: np.ndarray) -> np.ndarray:
        wish = np.zeros((len(numbers), 3), np.float32)
        self.cells = np.zeros((len(numbers), cells_in(self.brains, inputs.shape[1])), np.float32)  # 0 for the rules
        for row, number in enumerate(numbers):
            pilot = self.pilots[number]
            wish[row] = pilot(inputs[row : row + 1], np.zeros(1, int))[0]
            if isinstance(pilot, BrainPilot):
                self.cells[row] = pilot.cells[0]
        return wish

    def has_brain(self, number: int) -> bool:
        return isinstance(self.pilots[number], BrainPilot)
