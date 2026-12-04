"""PriceCallMC on synthetic draws (Class 6 lab). Standard library only."""

import math
import random
from statistics import NormalDist

_N = NormalDist()


def normal_draws(m, seed):
    """Yield m standard normal draws by inversion, u from random.Random(seed).

    random() returns u in [0, 1); inv_cdf(0) is undefined, so u = 0 is redrawn.
    """
    rng = random.Random(seed)
    inv_cdf = _N.inv_cdf
    for _ in range(m):
        u = rng.random()
        while u == 0.0:
            u = rng.random()
        yield inv_cdf(u)


def grid_draws(m):
    """Yield Z_i = inv_cdf((i - 1/2) / m), i = 1..m: an evenly spaced grid in u."""
    inv_cdf = _N.inv_cdf
    for i in range(1, m + 1):
        yield inv_cdf((i - 0.5) / m)


def black_scholes_call(S0, K, r, sigma, T):
    """Known answer for the checks."""
    d1 = (math.log(S0 / K) + (r + sigma * sigma / 2) * T) / (sigma * math.sqrt(T))
    d2 = d1 - sigma * math.sqrt(T)
    return S0 * _N.cdf(d1) - K * math.exp(-r * T) * _N.cdf(d2)


def _check(S0, K, sigma, T):
    if min(S0, K, sigma, T) <= 0:
        raise ValueError("S0, K, sigma and T must be positive")


def price_call_mc(S0, K, r, sigma, T, draws):
    """Version 1: running sums s and s2 of the undiscounted payoffs.

    Returns (estimate, standard_error); Theta(m) time, Theta(1) extra space.
    S_T > K exactly when Z > z_star, so draws at or below z_star (payoff 0) skip exp;
    discounting is a constant factor, applied once at the end.
    """
    _check(S0, K, sigma, T)
    a = S0 * math.exp((r - sigma * sigma / 2) * T)   # S_T = a * exp(b * Z)
    b = sigma * math.sqrt(T)
    z_star = math.log(K / a) / b
    exp = math.exp
    m = 0
    s = s2 = 0.0
    for z in draws:
        m += 1
        if z > z_star:
            p = a * exp(b * z) - K
            if p > 0.0:          # guards against rounding right at z_star
                s += p
                s2 += p * p
    if m < 2:
        raise ValueError("need at least 2 draws")
    c = s / m
    var = max(s2 - m * c * c, 0.0) / (m - 1)   # rounding can push s2 - m*c^2 below 0
    disc = math.exp(-r * T)
    return disc * c, disc * math.sqrt(var / m)


def price_call_mc_welford(S0, K, r, sigma, T, draws):
    """Version 2: Welford's update of mean and sum of squared deviations M.

    Same Theta(m) time and Theta(1) space, but no s2 - m*c^2 cancellation:
    M only ever adds delta*(y - mean) >= 0, so the variance cannot go negative.
    Same exp skip and final discounting as version 1.
    """
    _check(S0, K, sigma, T)
    a = S0 * math.exp((r - sigma * sigma / 2) * T)
    b = sigma * math.sqrt(T)
    z_star = math.log(K / a) / b
    exp = math.exp
    k = 0
    mean = M = 0.0
    for z in draws:
        k += 1
        y = 0.0
        if z > z_star:
            p = a * exp(b * z) - K
            if p > 0.0:
                y = p
        delta = y - mean
        mean += delta / k
        M += delta * (y - mean)
    if k < 2:
        raise ValueError("need at least 2 draws")
    disc = math.exp(-r * T)
    return disc * mean, disc * math.sqrt(M / (k - 1) / k)
