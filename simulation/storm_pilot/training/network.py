"""The same small brain as in pilots/brain.py, but in PyTorch.

Evolution only needs to use a brain. Deep learning also needs to know how the result changes if a weight changes a little.
PyTorch calculates that by itself. Everything else is the same, so a finished brain can fly with the normal BrainPilot.
"""

import numpy as np
import torch
from torch import nn

from storm_pilot.pilots.brain import CELLS, FASTEST, OUTPUTS
from storm_pilot.pilots.deep_brain import DeepBrainPilot


class Actor(nn.Module):
    """Decides. The answer is from -1 to 1 for forward, left and up."""

    def __init__(self, inputs: int, cells: int = CELLS):
        super().__init__()
        self.to_cells = nn.Linear(inputs, cells)
        self.to_wish = nn.Linear(cells, OUTPUTS)
        with torch.no_grad():
            self.to_wish.weight *= 0.1  # careful at the start: almost no wish at all
            self.to_wish.bias.zero_()

    def forward(self, inputs: torch.Tensor) -> torch.Tensor:
        return torch.tanh(self.to_wish(torch.tanh(self.to_cells(inputs))))

    def as_brain(self) -> np.ndarray:
        """All weights in one row, in the order that BrainPilot expects."""
        parts = [self.to_cells.weight.T, self.to_cells.bias, self.to_wish.weight.T, self.to_wish.bias]
        return torch.cat([part.detach().flatten() for part in parts]).numpy().astype(np.float32)


class DeepActor(nn.Module):
    """The same with several layers of cells, for the champion. A finished one flies with DeepBrainPilot."""

    def __init__(self, inputs: int, layers: list[int]):
        super().__init__()
        sizes = [inputs, *layers, OUTPUTS]
        self.layers = nn.ModuleList(nn.Linear(before, after) for before, after in zip(sizes, sizes[1:]))
        with torch.no_grad():
            self.layers[-1].weight *= 0.1  # careful at the start, like above
            self.layers[-1].bias.zero_()

    def forward(self, inputs: torch.Tensor) -> torch.Tensor:
        for layer in self.layers:
            inputs = torch.tanh(layer(inputs))
        return inputs

    def as_pilot(self) -> DeepBrainPilot:
        numbers = [(layer.weight.T, layer.bias) for layer in self.layers]
        return DeepBrainPilot([(weight.detach().cpu().numpy(), bias.detach().cpu().numpy()) for weight, bias in numbers])


class Critic(nn.Module):
    """Guesses how many rooms a drone will still get through. It only helps while learning and never flies."""

    def __init__(self, inputs: int, cells: int = 64):
        super().__init__()
        self.layers = nn.Sequential(
            nn.Linear(inputs, cells), nn.Tanh(), nn.Linear(cells, cells), nn.Tanh(), nn.Linear(cells, 1)
        )  # fmt: skip

    def forward(self, inputs: torch.Tensor) -> torch.Tensor:
        return self.layers(inputs)[..., 0]


def to_speed(decision: np.ndarray) -> np.ndarray:
    """From -1..1 to metres per second."""
    return np.clip(decision, -1, 1) * FASTEST
