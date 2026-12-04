"""Class 6 lab: Monte Carlo price of a European call. Standard library only."""
import random
from itertools import islice
from math import exp, fma, log, sqrt, sumprod
from statistics import NormalDist

INV, CDF = NormalDist().inv_cdf, NormalDist().cdf


def normal_draws(m, seed):
    # iter(f, None) calls f forever; filter(None, ...) drops u = 0, which is "draw again"
    return map(INV, islice(filter(None, iter(random.Random(seed).random, None)), m))


def grid_draws(m):
    return (INV((i - 0.5) / m) for i in range(1, m + 1))


def black_scholes_call(S0, K, r, sigma, T):
    v = sigma * sqrt(T)
    d1 = (log(S0 / K) + (r + sigma * sigma / 2) * T) / v
    return S0 * CDF(d1) - K * exp(-r * T) * CDF(d1 - v)


def _setup(S0, K, r, sigma, T):
    """S_T = a * exp(b * Z); d is the discount factor. The comparison also rejects NaN."""
    if not (S0 > 0 and K > 0 and sigma > 0 and T > 0):
        raise ValueError("S0, K, sigma and T must be positive")
    return S0 * exp((r - sigma * sigma / 2) * T), sigma * sqrt(T), exp(-r * T)


def price_call_mc_sums(S0, K, r, sigma, T, draws):
    """Version 1: running sums of the payoff and its square, as on the slide."""
    a, b, d = _setup(S0, K, r, sigma, T)
    m, s, s2 = 0, 0.0, 0.0
    for z in draws:
        m += 1
        y = a * exp(b * z) - K
        if not y <= 0:                          # written this way a NaN draw is not counted as zero
            s += y
            s2 += y * y
    if m < 2:
        raise ValueError("need at least two draws")
    c = s / m
    return d * c, d * sqrt(max(s2 - m * c * c, 0.0) / (m - 1) / m)   # rounding can make it negative


def price_call_mc(S0, K, r, sigma, T, draws):
    """Version 2: Welford's update on blocks of draws, so the sums run in C. Two groups (k, mean, M)
    and (n, y, My) merge to M + My + k * n / (k + n) * (y - mean)^2; n = 1 is Welford's update."""
    a, b, d = _setup(S0, K, r, sigma, T)
    zs = (log(K) - log(S0) - (r - sigma * sigma / 2) * T) / b
    draws = iter(draws)
    m, k, mean, M = 0, 0, 0.0, 0.0
    while block := list(islice(draws, 4096)):
        m += len(block)
        q = next((z for z in block if not z <= zs), None)       # first draw that pays; NaN counts
        if q is not None:
            p = exp(b * q)                                      # w is small: no cancellation below
            w = [exp(b * z) - p for z in block if not z <= zs]
            n = len(w)
            s = sum(w)
            g = fma(a, p, -K) + a * s / n - mean                # block mean minus running mean; a*p - K exact
            M += a * a * (sumprod(w, w) - s * s / n) + k * n / (k + n) * g * g
            k += n
            mean += g * n / k
    if m < 2:
        raise ValueError("need at least two draws")
    M += k * (m - k) / m * mean * mean                          # merge the m - k zero payoffs
    return d * max(mean, 0.0) * k / m, d * sqrt(M / (m - 1) / m)   # rounding at break-even
