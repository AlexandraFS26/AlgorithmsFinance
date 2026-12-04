"""Synthetic standard-normal draws, independent of option pricing."""

import random
from statistics import NormalDist


def normal_draws(m, seed):
    """Yield m normal draws from a private seeded random generator."""
    rng = random.Random(seed)
    normal = NormalDist()
    for _ in range(m):
        u = rng.random()
        # random() can return zero, where the inverse normal CDF is undefined.
        while u == 0.0:
            u = rng.random()
        yield normal.inv_cdf(u)


def grid_draws(m):
    """Yield normal quantiles at evenly spaced uniform midpoints."""
    normal = NormalDist()
    for i in range(1, m + 1):
        yield normal.inv_cdf((i - 0.5) / m)
