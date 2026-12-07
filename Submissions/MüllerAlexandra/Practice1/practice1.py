"""EstimateVaRES on loss scenarios (Practice exam 1). Standard library only.

Source: AlgorithmsFinance_Slides6.pdf, slide 29 "One complete execution".
VaR = A[k], ES = mean(A[k+1..m]) with k = ceil(alpha * m), one-based sorted order.
"""

import random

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


def estimate_var_es_v1(losses: list[float], alpha: float, seed: int) -> tuple[float, float]:
    """Version 1: randomized selection with a two-way partition."""
    raise NotImplementedError


def estimate_var_es_v2(losses: list[float], alpha: float, seed: int) -> tuple[float, float]:
    """Version 2: randomized selection with a three-way partition."""
    raise NotImplementedError
