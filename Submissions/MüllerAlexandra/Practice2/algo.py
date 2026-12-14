"""<Task name> (exam). Standard library only.

EXAM: rename this file and every function to the names the task prescribes,
and copy the task's exact signatures. Delete every EXAM comment before submitting.
"""

import math     # EXAM: delete every import that ends up unused
import random


def make_data(n, seed):
    """Seeded synthetic input, kept separate from the algorithm.

    random.Random(seed) gives a private generator: same seed, same data.
    """
    rng = random.Random(seed)
    raise NotImplementedError  # EXAM: generate exactly what the task specifies


def _check(*args):
    """Input checks exactly as specified by the task, nothing more."""
    raise NotImplementedError  # EXAM: raise ValueError for the specified invalid inputs


def algo_v1(data):
    """Version 1: as in the slide pseudocode. Returns <...>.

    Cost: Theta(<...>) time, Theta(<...>) extra space.
    """
    raise NotImplementedError


def algo_v2(data):
    """Version 2 (the one revision): <what changed and why it is faster / more stable>.

    Cost: Theta(<...>) time, Theta(<...>) extra space.
    """
    raise NotImplementedError
