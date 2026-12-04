import math
import random
from statistics import NormalDist

_inv_cdf = NormalDist().inv_cdf


def normal_draws(m, seed):
    rng = random.Random(seed)
    for _ in range(m):
        u = rng.random()
        while u == 0.0:  # inv_cdf(0) is undefined
            u = rng.random()
        yield _inv_cdf(u)


def grid_draws(m):
    for i in range(1, m + 1):
        yield _inv_cdf((i - 0.5) / m)


def black_scholes_call(S0, K, r, sigma, T):
    cdf = NormalDist().cdf
    v = sigma * math.sqrt(T)
    d1 = (math.log(S0 / K) + (r + sigma * sigma / 2) * T) / v
    return S0 * cdf(d1) - K * math.exp(-r * T) * cdf(d1 - v)


def _payoffs(S0, K, r, sigma, T, draws):
    if min(S0, K, sigma, T) <= 0:
        raise ValueError("S0, K, sigma and T must be positive")
    a = (r - sigma * sigma / 2) * T
    v = sigma * math.sqrt(T)
    disc = math.exp(-r * T)
    for z in draws:
        yield disc * max(S0 * math.exp(a + v * z) - K, 0.0)


def price_call_mc_sums(S0, K, r, sigma, T, draws):
    m, s, s2 = 0, 0.0, 0.0
    for y in _payoffs(S0, K, r, sigma, T, draws):
        m += 1
        s += y
        s2 += y * y
    if m < 2:
        raise ValueError("need at least two draws")
    c = s / m
    var = max((s2 - m * c * c) / (m - 1), 0.0)  # cancellation can make it slightly negative
    return c, math.sqrt(var / m)


def price_call_mc_welford(S0, K, r, sigma, T, draws):
    k, mean, M = 0, 0.0, 0.0
    for y in _payoffs(S0, K, r, sigma, T, draws):
        k += 1
        d = y - mean
        mean += d / k
        M += d * (y - mean)
    if k < 2:
        raise ValueError("need at least two draws")
    return mean, math.sqrt(M / (k - 1) / k)


price_call_mc = price_call_mc_welford
