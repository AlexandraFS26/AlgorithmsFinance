"""RandomizedQuickSort on scenario values (Practice 2). Standard library only.

Source: AlgorithmsFinance_Slides4.pdf, slides 9-11 (RandomPartition, RandomizedQuickSort)
and slide 15 ("The cost at n = 4, worked out").
"""

import random

DUPLICATE_VALUES = (-2.0, -1.0, 0.0, 1.0, 2.0)


def synthetic_values(m, seed, duplicates):
    """m seeded scenario values: uniform on [-1e6, 1e6], or m picks from DUPLICATE_VALUES.

    random.Random(seed) is a private generator: same arguments, same list.
    """
    if m < 0:
        raise ValueError("m must be >= 0")
    if type(seed) is not int:   # rejects bool too (type(True) is bool)
        raise ValueError("seed must be a non-boolean int")
    if type(duplicates) is not bool:
        raise ValueError("duplicates must be a bool")
    rng = random.Random(seed)
    if duplicates:
        return rng.choices(DUPLICATE_VALUES, k=m)
    return [rng.uniform(-1_000_000.0, 1_000_000.0) for _ in range(m)]


def randomized_quicksort_v1(values, seed):
    """Version 1: slide RandomizedQuickSort with the two-way RandomPartition."""
    raise NotImplementedError


def randomized_quicksort_v2(values, seed):
    """Version 2: three-way partition (< p, = p, > p)."""
    raise NotImplementedError
