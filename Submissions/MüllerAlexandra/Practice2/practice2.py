"""RandomizedQuickSort on scenario values (Practice 2). Standard library only.

Source: AlgorithmsFinance_Slides4.pdf, slides 9-11 (RandomPartition, RandomizedQuickSort)
and slide 15 ("The cost at n = 4, worked out").
"""

import math
import random

DUPLICATE_VALUES = (-2.0, -1.0, 0.0, 1.0, 2.0)


def synthetic_values(m: int, seed: int, duplicates: bool) -> list[float]:
    """m seeded scenario values: uniform on [-1e6, 1e6], or m picks from DUPLICATE_VALUES.

    random.Random(seed) is a private generator: same arguments, same list.
    """
    if type(m) is not int or m < 0:
        raise ValueError("m must be a non-boolean int >= 0")
    if type(seed) is not int:   # rejects bool too (type(True) is bool)
        raise ValueError("seed must be a non-boolean int")
    if type(duplicates) is not bool:
        raise ValueError("duplicates must be a bool")
    rng = random.Random(seed)
    if duplicates:
        return rng.choices(DUPLICATE_VALUES, k=m)
    return [rng.uniform(-1_000_000.0, 1_000_000.0) for _ in range(m)]


def _check(values, seed):
    """ValueError for a non-int or bool seed, or for any item that is not a finite float."""
    if type(seed) is not int:
        raise ValueError("seed must be a non-boolean int")
    if not {float}.issuperset(map(type, values)) or not all(map(math.isfinite, values)):
        raise ValueError("values must be finite floats")


def randomized_quicksort_v1(values: list[float], seed: int) -> tuple[list[float], int]:
    """Version 1: slide RandomizedQuickSort with the two-way RandomPartition (Slides4, slides 9-11).

    Sorts a copy, so the caller's list is unchanged. An explicit stack replaces the recursion,
    because runs of equal keys shrink by one per partition (far deeper than Python's ~1000
    frames); the left part is popped first, so pivots are drawn in the slide's recursive order.
    A partition of s keys compares the other s - 1 keys with the pivot, added once per partition.
    Expected Theta(m log m) on distinct keys; Theta(m^2) when many keys are equal, since all of
    them go right. Theta(m) extra space for the copy and the stack.
    """
    _check(values, seed)
    a = list(values)
    rng = random.Random(seed)
    comparisons = 0
    stack = [(0, len(a) - 1)]
    while stack:
        lo, hi = stack.pop()
        if lo >= hi:
            continue
        k = rng.randint(lo, hi)              # line 1: the only random step
        a[k], a[hi] = a[hi], a[k]            # line 2: pivot to the end
        p = a[hi]
        b = lo
        for j in range(lo, hi):              # lines 3-5: keys < p into the left block
            if a[j] < p:
                a[b], a[j] = a[j], a[b]
                b += 1
        a[b], a[hi] = a[hi], a[b]            # line 6: pivot between the blocks
        comparisons += hi - lo
        stack.append((b + 1, hi))            # right part waits; left part is sorted first
        stack.append((lo, b - 1))
    return a, comparisons


def randomized_quicksort_v2(values: list[float], seed: int) -> tuple[list[float], int]:
    """Version 2 (the revision): randomized three-way partition (Dijkstra's Dutch flag), in place.

    One scan puts keys < p left, = p in the middle and > p right; the middle block is final
    and never compared again, so a run of g equal keys costs g - 1 comparisons instead of
    g(g - 1)/2. Each key is classified once per partition (one three-way comparison, s - 1 per
    part of s keys); parts with fewer than two keys are not pushed. Expected Theta(m log m) on
    distinct keys, Theta(m) with a fixed number of distinct values; Theta(m) extra space.
    """
    _check(values, seed)
    a = list(values)
    rng = random.Random(seed)
    comparisons = 0
    stack = [(0, len(a) - 1)] if len(a) > 1 else []
    while stack:
        lo, hi = stack.pop()
        k = rng.randint(lo, hi)
        p = a[k]
        a[k] = a[lo]
        a[lo] = p
        lt, i, gt = lo, lo + 1, hi           # a[lo:lt] < p, a[lt:i] = p, a[gt+1:hi+1] > p
        while i <= gt:
            x = a[i]
            if x < p:
                a[i] = a[lt]
                a[lt] = x
                lt += 1
                i += 1
            elif x > p:
                a[i] = a[gt]
                a[gt] = x
                gt -= 1
            else:
                i += 1
        comparisons += hi - lo
        if gt + 1 < hi:                      # right part waits; left part is sorted first
            stack.append((gt + 1, hi))
        if lo < lt - 1:
            stack.append((lo, lt - 1))
    return a, comparisons
