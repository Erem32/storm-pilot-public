"""A pilot made of hand-written rules. It is the opponent the AI has to beat, and it gets exactly the same 25 inputs.

1. The way ahead is free: fly forward and drift towards the middle.
2. Something is ahead: slow down, find the laser that reaches furthest past it, and go to that side.
3. Something is close: move away from it.
"""

import numpy as np

from storm_pilot.senses.inputs import LASERS, split_inputs
from storm_pilot.senses.lasers import NORMAL

# Found by trying about 1000 random combinations on training courses.
FASTEST, SLOWEST = 3.3, 0.55  # metres per second
LOOK_AHEAD = 3.8  # metres. Something closer than this is "ahead"
STOP_BEFORE = 0.4  # metres
BRAKING = 1.15  # metres per second for every metre that is free
SIDEWAYS, UP_DOWN = 3.8, 2.8  # metres per second while dodging
WORTH_IT = 0.8  # metres a laser must reach further to count as a way past
KEEP_AWAY = 2.0  # metres
PUSH_AWAY = 1.9  # how strongly it moves away from close things
TO_THE_MIDDLE = 0.5

FRONT = NORMAL.directions[: LASERS - 2]  # the 15 lasers without up and down
MIDDLE = 7  # the laser that looks straight ahead
SIDE = FRONT[:, 1:] / np.maximum(np.linalg.norm(FRONT[:, 1:], axis=1, keepdims=True), 0.01)  # left and up, length 1


def follow_rules(inputs: np.ndarray, numbers: np.ndarray) -> np.ndarray:
    lasers, _, to_the_middle, _ = split_inputs(inputs)
    front, up, down = lasers[:, :-2], lasers[:, -2], lasers[:, -1]

    reach = front * FRONT[:, 0]  # how far each laser gets, measured straight ahead
    ahead = reach[:, MIDDLE]
    blocked = (ahead < LOOK_AHEAD)[:, None]

    forward = np.clip(BRAKING * (ahead - STOP_BEFORE), SLOWEST, FASTEST)
    sideways_and_up = np.where(blocked, _dodge(reach, ahead, to_the_middle), TO_THE_MIDDLE * to_the_middle)

    closeness = np.clip(1 - front / KEEP_AWAY, 0, None)  # 0 is far, 1 is touching
    sideways_and_up -= PUSH_AWAY * closeness @ FRONT[:, 1:]
    sideways_and_up[:, 1] += PUSH_AWAY * (np.clip(KEEP_AWAY - down, 0, None) - np.clip(KEEP_AWAY - up, 0, None))
    return np.column_stack([forward, sideways_and_up])


def _dodge(reach, ahead, to_the_middle):
    """Which way to go around the thing ahead: to the laser that reaches furthest, or else to where more space is."""
    further = reach - ahead[:, None]
    best = further.argmax(axis=1)
    found_a_way = further.max(axis=1) > WORTH_IT
    more_space = np.column_stack([np.where(to_the_middle[:, 0] < 0, -1, 1), np.zeros(len(reach))])
    direction = np.where(found_a_way[:, None], SIDE[best], more_space)
    return direction * [SIDEWAYS, UP_DOWN]
