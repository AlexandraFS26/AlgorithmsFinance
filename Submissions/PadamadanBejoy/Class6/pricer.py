from random import Random
from statistics import NormalDist
from math import exp, log, sqrt

N = NormalDist()


def normal_draws(m, seed):
    rng = Random(seed)
    for _ in range(m):
        u = rng.random()
        while u == 0.0:          # inv_cdf(0) is undefined: draw again
            u = rng.random()
        yield N.inv_cdf(u)


def grid_draws(m):
    for i in range(1, m + 1):
        yield N.inv_cdf((i - 0.5) / m)


def black_scholes_call(S0, K, r, sigma, T):
    d1 = (log(S0 / K) + (r + sigma**2 / 2) * T) / (sigma * sqrt(T))
    d2 = d1 - sigma * sqrt(T)
    return S0 * N.cdf(d1) - K * exp(-r * T) * N.cdf(d2)


def _check(S0, K, sigma, T):
    if S0 <= 0 or K <= 0 or sigma <= 0 or T <= 0:
        raise ValueError("S0, K, sigma and T must be positive")


def price_call_mc_sums(S0, K, r, sigma, T, draws):
    _check(S0, K, sigma, T)
    drift = (r - sigma**2 / 2) * T
    vol = sigma * sqrt(T)
    disc = exp(-r * T)
    m, s, s2 = 0, 0.0, 0.0
    for z in draws:
        y = disc * max(S0 * exp(drift + vol * z) - K, 0.0)
        m += 1
        s += y
        s2 += y * y
    if m < 2:
        raise ValueError("need at least two draws")
    c = s / m
    var = max((s2 - m * c * c) / (m - 1), 0.0)   # rounding can make it slightly negative
    return c, sqrt(var / m)


def price_call_mc_welford(S0, K, r, sigma, T, draws):
    _check(S0, K, sigma, T)
    drift = (r - sigma**2 / 2) * T
    vol = sigma * sqrt(T)
    disc = exp(-r * T)
    k, mean, M = 0, 0.0, 0.0
    for z in draws:
        y = disc * max(S0 * exp(drift + vol * z) - K, 0.0)
        k += 1
        delta = y - mean
        mean += delta / k
        M += delta * (y - mean)
    if k < 2:
        raise ValueError("need at least two draws")
    return mean, sqrt(M / (k - 1) / k)