"""EstimateVaRES on loss scenarios (Practice exam 1). Standard library only.

Source: AlgorithmsFinance_Slides6.pdf, slide 29 "One complete execution".
VaR = A[k], ES = mean(A[k+1..m]) with k = ceil(alpha * m), one-based sorted order.
"""

import math
import random
from itertools import chain

DUPLICATE_VALUES = (-40.0, -10.0, 0.0, 10.0, 40.0)


def _check_seed(seed):
    if type(seed) is not int:          # also rejects bool, a subclass of int
        raise ValueError("seed must be an int and not a bool")


def synthetic_losses(m: int, seed: int) -> list[float]:
    """m losses drawn from Normal(0, 20) by a private random.Random(seed)."""
    _check_seed(seed)
    if m < 0:
        raise ValueError("m must be >= 0")
    gauss = random.Random(seed).gauss
    return [gauss(0.0, 20.0) for _ in range(m)]


def duplicate_losses(m: int, seed: int) -> list[float]:
    """m losses chosen uniformly from five values: many repeats (duplicate-heavy case)."""
    _check_seed(seed)
    if m < 0:
        raise ValueError("m must be >= 0")
    return random.Random(seed).choices(DUPLICATE_VALUES, k=m)


def _check(losses, alpha, seed):
    """Input checks of the task; returns k = ceil(alpha * m) (one-based)."""
    _check_seed(seed)
    m = len(losses)
    if m < 2:
        raise ValueError("need at least 2 losses")
    if not (math.isfinite(alpha) and 0.0 < alpha < 1.0):
        raise ValueError("alpha must be finite and strictly between 0 and 1")
    # set(map(...)) and all(map(...)) loop in C; ints and bools are not floats.
    if set(map(type, losses)) != {float} or not all(map(math.isfinite, losses)):
        raise ValueError("every loss must be a finite float")
    k = math.ceil(alpha * m)
    if k >= m:
        raise ValueError("no losses after position k: ES undefined")
    return k


def estimate_var_es_v1(losses: list[float], alpha: float, seed: int) -> tuple[float, float]:
    """Version 1: randomized selection with a two-way (Hoare) partition on a copy.

    Each round splits a[lo..hi] around a random pivot p into a part <= p and a part >= p
    and keeps only the part holding position k; afterwards a[k:] holds exactly A[k+1..m].
    Cost: Theta(m) expected time, Theta(m) extra space (the copy); loop, no recursion.
    """
    k = _check(losses, alpha, seed)
    a = list(losses)                 # never touch the caller's list
    randint = random.Random(seed).randint
    t = k - 1                        # zero-based position of A[k]
    lo, hi = 0, len(a) - 1
    while lo < hi:
        p = a[randint(lo, hi)]
        i, j = lo, hi
        while i <= j:
            while a[i] < p:
                i += 1
            while a[j] > p:
                j -= 1
            if i <= j:
                a[i], a[j] = a[j], a[i]
                i += 1
                j -= 1
        # now a[lo..j] <= p, a[j+1..i-1] == p, a[i..hi] >= p
        if t <= j:
            hi = j
        elif t >= i:
            lo = i
        else:
            break                    # t lies in the block equal to p
    return a[t], math.fsum(a[k:]) / (len(a) - k)


def estimate_var_es_v2(losses: list[float], alpha: float, seed: int) -> tuple[float, float]:
    """Version 2: randomized selection with a three-way partition (< p, == p, > p).

    Values equal to the pivot form one block that is never revisited: if position k falls
    in it, selection stops at once, so duplicate-heavy data needs only a few rounds.
    Partitions are new lists built by comprehensions (the caller's list is only read);
    the "< p" list is built only when A[k] is not above p, so many rounds need one pass.
    Discarded upper parts are kept so ES sums exactly A[k+1..m].
    Cost: Theta(m) expected time, Theta(m) extra space; loop, no recursion.
    """
    k = _check(losses, alpha, seed)
    m = len(losses)
    choice = random.Random(seed).choice
    a, t = losses, k - 1             # t: zero-based position of A[k] within a
    upper = []                       # discarded parts, all above the final VaR
    while True:
        p = choice(a)
        gt = [x for x in a if x > p]
        n_le = len(a) - len(gt)      # elements < p or == p
        if t >= n_le:                # A[k] > p: the "< p" list is not needed
            t -= n_le
            a = gt
            continue
        lt = [x for x in a if x < p]
        if t < len(lt):
            upper.append(gt)
            upper.append([p] * (n_le - len(lt)))
            a = lt
        else:                        # A[k] == p: done
            upper.append([p] * (n_le - t - 1))   # equal copies after position k
            upper.append(gt)
            return p, math.fsum(chain.from_iterable(upper)) / (m - k)
