"""Synthetic draws for Class 6."""

from random import Random
from statistics import NormalDist


def normal_draws(m, seed):
    """Yield m independent normal draws from a locally seeded generator."""
    rng = Random(seed)
    inverse_cdf = NormalDist().inv_cdf
    for _ in range(m):
        u = rng.random()
        while u == 0.0:
            u = rng.random()
        yield inverse_cdf(u)


def grid_draws(m):
    """Yield the normal quantiles at the m uniform midpoint probabilities."""
    inverse_cdf = NormalDist().inv_cdf
    for i in range(m):
        yield inverse_cdf((i + 0.5) / m)
