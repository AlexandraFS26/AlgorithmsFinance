"""Synthetic draws, kept separate from option pricing."""

import random
from statistics import NormalDist


def normal_draws(m, seed):
    uniform = random.Random(seed).random
    inverse_normal = NormalDist().inv_cdf
    for _ in range(m):
        u = uniform()
        while u == 0.0:
            u = uniform()
        yield inverse_normal(u)


def grid_draws(m):
    inverse_normal = NormalDist().inv_cdf
    for i in range(1, m + 1):
        yield inverse_normal((i - 0.5) / m)
