"""The autopilot turns a wish ("fly forward at 3 m/s") into motor power and a lean.

A drone can only push in one direction: where its top points. To go forward it has to lean forward first, so part of the
push points forward. This is what the stabiliser of a real drone does too.
"""

import numpy as np

EAGERNESS = 2.5  # how hard it corrects a wrong speed
WEAKEST_PUSH = 3.0  # metres per second, every second. 9.81 is just enough to hover
STRONGEST_PUSH = 2 * 9.81
STEEPEST_LEAN = 0.9  # 0 is level, 1 is 45 degrees


def steer(wish: np.ndarray, velocity: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Returns the power of the motors and the direction the drone's top should point to."""
    missing = EAGERNESS * (wish - velocity)
    power = np.clip(missing[:, 2:] + 9.81, WEAKEST_PUSH, STRONGEST_PUSH)
    lean = np.clip(missing[:, :2] / power, -STEEPEST_LEAN, STEEPEST_LEAN)

    top = np.concatenate([lean, np.ones_like(power)], axis=1)
    top /= np.sqrt((top * top).sum(axis=1, keepdims=True))
    return power, top
