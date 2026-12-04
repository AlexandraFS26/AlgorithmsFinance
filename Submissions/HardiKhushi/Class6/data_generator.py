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
