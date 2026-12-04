import random
from math import exp, log, sqrt
from statistics import NormalDist

_inv = NormalDist().inv_cdf


def normal_draws(m, seed):
    """m standard normals by inverse CDF of uniforms; u == 0 would give -inf, so redraw."""
    rnd = random.Random(seed).random
    inv = _inv
    for _ in range(m):
        u = rnd()
        while u == 0:
            u = rnd()
        yield inv(u)


def grid_draws(m):
    """Deterministic midpoint grid: z_i = Phi^-1((i + 1/2) / m)."""
    for i in range(m):
        yield _inv((i + 0.5) / m)


def black_scholes_call(S0, K, r, sigma, T):
    d1 = (log(S0 / K) + (r + sigma * sigma / 2) * T) / (sigma * sqrt(T))
    d2 = d1 - sigma * sqrt(T)
    N = NormalDist().cdf
    return S0 * N(d1) - K * exp(-r * T) * N(d2)


def _setup(S0, K, r, sigma, T):
    if min(S0, K, sigma, T) <= 0:
        raise ValueError("S0, K, sigma, T must be positive")
    # S_T = S0 exp(drift + vol z); disc discounts the payoff
    return (r - sigma * sigma / 2) * T, sigma * sqrt(T), exp(-r * T)


def price_call_mc_sums(S0, K, r, sigma, T, draws):
    """Running sums s = sum(X), s2 = sum(X^2) of discounted payoffs X; var = (s2 - s^2/m)/(m-1)."""
    drift, vol, disc = _setup(S0, K, r, sigma, T)
    a, e = S0 * exp(drift), exp
    m = s = s2 = 0
    for z in draws:
        x = a * e(vol * z) - K
        m += 1
        if x > 0:  # zero payoffs add nothing
            s += x
            s2 += x * x
    if m < 2:
        raise ValueError("need at least 2 draws")
    var = max((s2 - s * s / m) / (m - 1), 0)  # rounding can push it slightly below 0
    return disc * (s / m), disc * sqrt(var / m)  # discounting is linear, so it scales mean and SE


def price_call_mc_welford(S0, K, r, sigma, T, draws):
    """Welford update of mean and M2 = sum (X - mean)^2; var = M2/(m-1), no cancellation."""
    drift, vol, disc = _setup(S0, K, r, sigma, T)
    a, e = S0 * exp(drift), exp
    m = mean = M2 = 0
    for z in draws:
        x = a * e(vol * z) - K
        if x < 0:
            x = 0.0
        m += 1
        d = x - mean
        mean += d / m
        M2 += d * (x - mean)
    if m < 2:
        raise ValueError("need at least 2 draws")
    return disc * mean, disc * sqrt(M2 / (m - 1) / m)  # discounting is linear, so it scales mean and SE
