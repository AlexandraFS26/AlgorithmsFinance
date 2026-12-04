"""Discounted European call pricing: original sums and revised Welford."""

from math import exp, log, sqrt
from statistics import NormalDist


def price_call_mc_sums(S0, K, r, sigma, T, draws):
    if S0 <= 0 or K <= 0 or sigma <= 0 or T <= 0:
        raise ValueError("S0, K, sigma and T must be positive")
    drift = (r - 0.5 * sigma * sigma) * T
    scale = sigma * sqrt(T)
    discount = exp(-r * T)
    m = 0
    s = s2 = 0.0
    for z in draws:
        y = discount * max(S0 * exp(drift + scale * z) - K, 0.0)
        m += 1
        s += y
        s2 += y * y
    if m < 2:
        raise ValueError("at least two draws are required")
    estimate = s / m
    # Cancellation can make a zero variance slightly negative.
    variance_sum = max(0.0, s2 - m * estimate * estimate)
    return estimate, sqrt(variance_sum / (m * (m - 1)))


def price_call_mc(S0, K, r, sigma, T, draws):
    if S0 <= 0 or K <= 0 or sigma <= 0 or T <= 0:
        raise ValueError("S0, K, sigma and T must be positive")
    drift = (r - 0.5 * sigma * sigma) * T
    scale = sigma * sqrt(T)
    discount = exp(-r * T)
    m = 0
    mean = M2 = 0.0
    for z in draws:
        y = discount * max(S0 * exp(drift + scale * z) - K, 0.0)
        m += 1
        delta = y - mean
        mean += delta / m
        M2 += delta * (y - mean)
    if m < 2:
        raise ValueError("at least two draws are required")
    return mean, sqrt(M2 / (m * (m - 1)))


def black_scholes_call(S0, K, r, sigma, T):
    scale = sigma * sqrt(T)
    d1 = (log(S0 / K) + (r + 0.5 * sigma * sigma) * T) / scale
    d2 = d1 - scale
    cdf = NormalDist().cdf
    return S0 * cdf(d1) - K * exp(-r * T) * cdf(d2)
