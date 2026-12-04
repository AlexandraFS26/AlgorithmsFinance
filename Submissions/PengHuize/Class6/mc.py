import random
from math import exp, log, sqrt
from statistics import NormalDist

N = NormalDist()


def normal_draws(m, seed):
    rng = random.Random(seed)
    for _ in range(m):
        u = rng.random()
        while u == 0.0:  # random() is in [0, 1); inv_cdf(0) is undefined
            u = rng.random()
        yield N.inv_cdf(u)


def grid_draws(m):
    # midpoints (i - 1/2)/m avoid u = 0 and u = 1, where inv_cdf is infinite
    for i in range(1, m + 1):
        yield N.inv_cdf((i - 0.5) / m)


def black_scholes_call(S0, K, r, sigma, T):
    d1 = (log(S0 / K) + (r + sigma**2 / 2) * T) / (sigma * sqrt(T))
    d2 = d1 - sigma * sqrt(T)
    return S0 * N.cdf(d1) - K * exp(-r * T) * N.cdf(d2)


def _check(S0, K, sigma, T):
    if min(S0, K, sigma, T) <= 0:
        raise ValueError("S0, K, sigma and T must be positive")


def price_call_mc_sums(S0, K, r, sigma, T, draws):
    _check(S0, K, sigma, T)
    drift, vol, disc = (r - sigma**2 / 2) * T, sigma * sqrt(T), exp(-r * T)
    m, s, s2 = 0, 0.0, 0.0
    for z in draws:
        y = disc * max(S0 * exp(drift + vol * z) - K, 0.0)
        m, s, s2 = m + 1, s + y, s2 + y * y
    if m < 2:
        raise ValueError("need at least two draws")
    c = s / m
    # s2 - m*c^2 cancels two nearly equal numbers; rounding can make it < 0
    var = max(s2 - m * c * c, 0.0) / (m - 1)
    return c, sqrt(var / m)


def price_call_mc_welford(S0, K, r, sigma, T, draws):
    _check(S0, K, sigma, T)
    drift, vol, disc = (r - sigma**2 / 2) * T, sigma * sqrt(T), exp(-r * T)
    m, mean, M = 0, 0.0, 0.0
    for z in draws:
        y = disc * max(S0 * exp(drift + vol * z) - K, 0.0)
        m += 1
        delta = y - mean
        mean += delta / m
        M += delta * (y - mean)  # sum of squared deviations, never negative
    if m < 2:
        raise ValueError("need at least two draws")
    return mean, sqrt(M / (m - 1) / m)
