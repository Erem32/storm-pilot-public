"""Turning things in 3D with quaternions.

A quaternion is four numbers (w, x, y, z) that say how a drone is turned. The part x, y, z is the axis it turned around,
and w says how far. Level is (1, 0, 0, 0). Every function works on many drones at once, one per row.
"""

import numpy as np

UP = np.array([0, 0, 1], np.float32)


def rotate(rotation: np.ndarray, direction: np.ndarray) -> np.ndarray:
    """From the drone's view to the world. "Up for the drone" becomes "where its top points in the corridor"."""
    w, axis = rotation[:, :1], rotation[:, 1:]
    half = 2 * cross(axis, direction)
    return direction + w * half + cross(axis, half)


def rotate_back(rotation: np.ndarray, direction: np.ndarray) -> np.ndarray:
    """From the world to the drone's view, so the opposite of rotate."""
    opposite = rotation * np.array([1, -1, -1, -1], np.float32)
    return rotate(opposite, direction)


def turn(rotation: np.ndarray, spin: np.ndarray, seconds: float) -> np.ndarray:
    """The new rotation after turning for a short time. Spin says how fast it turns around its own three axes."""
    w, axis = rotation[:, :1], rotation[:, 1:]
    change = np.empty_like(rotation)
    change[:, :1] = -(axis * spin).sum(axis=1, keepdims=True)
    change[:, 1:] = w * spin + cross(axis, spin)
    turned = rotation + change * (seconds / 2)
    # Small steps slowly spoil the length, and a rotation must always have length 1.
    return turned / np.sqrt((turned * turned).sum(axis=1, keepdims=True))


def cross(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """The direction that stands at a right angle on both a and b. Much faster here than np.cross."""
    ax, ay, az = a[..., 0], a[..., 1], a[..., 2]
    bx, by, bz = b[..., 0], b[..., 1], b[..., 2]
    return np.stack([ay * bz - az * by, az * bx - ax * bz, ax * by - ay * bx], axis=-1)
