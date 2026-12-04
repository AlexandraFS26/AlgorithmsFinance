import math
import random
from statistics import NormalDist

PHI = NormalDist()


def normal_draws(m, seed):
    rnd = random.Random(seed).random
    inv = PHI.inv_cdf
    for _ in range(m):
        u = rnd()
        while u == 0.0:  # inv_cdf(0) is undefined (-infinity)
            u = rnd()
        yield inv(u)


def grid_draws(m):
    inv = PHI.inv_cdf
    for i in range(1, m + 1):
        yield inv((i - 0.5) / m)


def black_scholes_call(S0, K, r, sigma, T):
    d1 = (math.log(S0 / K) + (r + sigma**2 / 2) * T) / (sigma * math.sqrt(T))
    d2 = d1 - sigma * math.sqrt(T)
    return S0 * PHI.cdf(d1) - K * math.exp(-r * T) * PHI.cdf(d2)


def _setup(S0, K, r, sigma, T):
    """Input checks. The pricers use S_T = a * exp(vol * Z) and discount once at the
    end: mean and standard deviation both scale with the constant factor disc."""
    if min(S0, K, sigma, T) <= 0:
        raise ValueError("S0, K, sigma and T must be positive")
    return S0 * math.exp((r - sigma**2 / 2) * T), sigma * math.sqrt(T), math.exp(-r * T)


def price_call_mc_sums(S0, K, r, sigma, T, draws):
    a, vol, disc = _setup(S0, K, r, sigma, T)
    exp = math.exp
    m = 0
    s = s2 = 0.0
    for m, z in enumerate(draws, 1):
        y = a * exp(vol * z) - K
        if y > 0.0:  # a zero payoff adds nothing to s or s2
            s += y
            s2 += y * y
    if m < 2:
        raise ValueError("need at least two draws")
    c = s / m
    var = max(s2 - m * c * c, 0.0) / (m - 1)  # rounding can make s2 - m c^2 negative
    return disc * c, disc * math.sqrt(var / m)


def price_call_mc(S0, K, r, sigma, T, draws):
    """Revised version: Welford's update instead of the two sums."""
    a, vol, disc = _setup(S0, K, r, sigma, T)
    exp = math.exp
    k = 0
    mean = M = 0.0
    for k, z in enumerate(draws, 1):
        y = a * exp(vol * z) - K
        if y < 0.0:
            y = 0.0
        delta = y - mean
        mean += delta / k
        M += delta * (y - mean)
    if k < 2:
        raise ValueError("need at least two draws")
    return disc * mean, disc * math.sqrt(M / (k - 1) / k)
