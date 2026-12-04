"""PriceCallMC (Class 6) and the Black-Scholes price it is checked against."""
from math import exp, log, sqrt
from statistics import NormalDist

_cdf = NormalDist().cdf


def black_scholes_call(S0, K, r, sigma, T):
    """Closed-form European call price under geometric Brownian motion."""
    d1 = (log(S0 / K) + (r + 0.5 * sigma * sigma) * T) / (sigma * sqrt(T))
    d2 = d1 - sigma * sqrt(T)
    return S0 * _cdf(d1) - K * exp(-r * T) * _cdf(d2)


def _log_price_terms(S0, K, sigma, T, r):
    """Check inputs; return a, v with ln S_T = a + v * Z."""
    if S0 <= 0 or K <= 0 or sigma <= 0 or T <= 0:
        raise ValueError("S0, K, sigma and T must be positive")
    return log(S0) + (r - 0.5 * sigma * sigma) * T, sigma * sqrt(T)


def price_call_mc_sums(S0, K, r, sigma, T, draws):
    """Version 1: estimate the call price from standard normal draws (any iterable).

    Returns (estimate, standard_error). Streams the draws: two running sums,
    no draw is stored. The discount factor is applied once at the end.
    """
    a, v = _log_price_terms(S0, K, sigma, T, r)
    s = s2 = 0.0
    m = 0
    for z in draws:
        m += 1
        y = exp(a + v * z) - K
        if y > 0.0:
            s += y
            s2 += y * y
    if m < 2:
        raise ValueError("need at least two draws")
    c = s / m
    # s2 - m c^2 subtracts two nearly equal numbers; for seven equal payoffs it
    # comes out as -3.6e-15 and sqrt fails. Clamp at 0 (Welford avoids this).
    var = max((s2 - m * c * c) / (m - 1), 0.0)
    disc = exp(-r * T)
    return disc * c, disc * sqrt(var / m)


def price_call_mc_welford(S0, K, r, sigma, T, draws):
    """Version 2: same interface and result, variance by Welford's update.

    Updates the mean and the sum of squared deviations M once per draw, so it
    never subtracts two large, nearly equal sums.
    """
    a, v = _log_price_terms(S0, K, sigma, T, r)
    k = 0
    mean = M = 0.0
    for z in draws:
        y = exp(a + v * z) - K
        if y < 0.0:
            y = 0.0
        k += 1
        d = y - mean
        mean += d / k
        M += d * (y - mean)
    if k < 2:
        raise ValueError("need at least two draws")
    disc = exp(-r * T)
    return disc * mean, disc * sqrt(M / (k - 1) / k)


def price_call_mc(S0, K, r, sigma, T, draws):
    """Version 3, the final one: Welford's update on the positive payoffs only.

    S_T > K exactly when Z > z_star = (ln K - a) / v. Draws at or below z_star
    have payoff 0: they are only counted, with no exp and no update (46% of the
    draws in the running case). At the end the zero payoffs are merged in one
    step: combining k values (mean u, squared deviations M) with n - k zeros
    gives mean u k / n and squared deviations M + u^2 k (n - k) / n.
    """
    a, v = _log_price_terms(S0, K, sigma, T, r)
    z_star = (log(K) - a) / v
    n = k = 0
    mean = M = 0.0
    for z in draws:
        n += 1
        if z > z_star:
            y = exp(a + v * z) - K
            if y > 0.0:  # rounding can leave y <= 0 right at z_star: a zero payoff
                k += 1
                d = y - mean
                mean += d / k
                M += d * (y - mean)
    if n < 2:
        raise ValueError("need at least two draws")
    M += mean * mean * k * (n - k) / n
    disc = exp(-r * T)
    return disc * mean * k / n, disc * sqrt(M / (n - 1) / n)
