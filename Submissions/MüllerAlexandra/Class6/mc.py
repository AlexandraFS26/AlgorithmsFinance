"""PriceCallMC on synthetic draws (Class 6 lab). Standard library only."""

import math
import random
from statistics import NormalDist

_PHI_INV = NormalDist().inv_cdf


def normal_draws(m, seed):
    """Yield m standard normal draws by inversion, u from random.Random(seed).

    random() returns u in [0, 1); inv_cdf(0) is undefined, so u = 0 is redrawn.
    """
    rng = random.Random(seed)
    for _ in range(m):
        u = rng.random()
        while u == 0.0:
            u = rng.random()
        yield _PHI_INV(u)


def black_scholes_call(S0, K, r, sigma, T):
    """Known answer for the checks."""
    raise NotImplementedError


def price_call_mc(S0, K, r, sigma, T, draws):
    """Version 1: running sums s and s2. Returns (estimate, standard_error)."""
    raise NotImplementedError


def price_call_mc_welford(S0, K, r, sigma, T, draws):
    """Version 2: Welford's update. Returns (estimate, standard_error)."""
    raise NotImplementedError
