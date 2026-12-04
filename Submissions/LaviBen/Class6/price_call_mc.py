"""European call pricing for Class 6."""

from math import exp, log, sqrt
from statistics import NormalDist


def _validate(S0, K, sigma, T):
    if min(S0, K, sigma, T) <= 0:
        raise ValueError("S0, K, sigma, and T must be positive")


def _payoffs(S0, K, r, sigma, T, draws):
    _validate(S0, K, sigma, T)
    drift = (r - 0.5 * sigma**2) * T
    scale = sigma * sqrt(T)
    discount = exp(-r * T)
    for z in draws:
        intrinsic = S0 * exp(drift + scale * z) - K
        yield discount * (0.0 if intrinsic < 0.0 else intrinsic)


def price_call_mc(S0, K, r, sigma, T, draws):
    """Return the estimated price and its standard error using running sums."""
    m = 0
    total = squares = 0.0
    constant = True
    for m, payoff in enumerate(_payoffs(S0, K, r, sigma, T, draws), 1):
        total += payoff
        squares += payoff * payoff
        if constant:
            if m == 1:
                first = payoff
            elif payoff != first:
                constant = False
    if m < 2:
        raise ValueError("at least two draws are required")
    # Even exactly constant payoffs can leave a positive rounding residual.
    if constant:
        return first, 0.0
    estimate = total / m
    # Roundoff can make the centered sum of squares slightly negative.
    centered = max(0.0, squares - m * estimate**2)
    return estimate, sqrt(centered / (m * (m - 1)))


def price_call_mc_welford(S0, K, r, sigma, T, draws):
    """Return the estimated price and its standard error using Welford's update."""
    m = 0
    estimate = centered = 0.0
    for m, payoff in enumerate(_payoffs(S0, K, r, sigma, T, draws), 1):
        delta = payoff - estimate
        estimate += delta / m
        centered += delta * (payoff - estimate)
    if m < 2:
        raise ValueError("at least two draws are required")
    return estimate, sqrt(centered / (m * (m - 1)))


def black_scholes_call(S0, K, r, sigma, T):
    """Return the Black–Scholes call price for a stock with no dividends."""
    _validate(S0, K, sigma, T)
    scale = sigma * sqrt(T)
    d1 = (log(S0 / K) + (r + 0.5 * sigma**2) * T) / scale
    d2 = d1 - scale
    cdf = NormalDist().cdf
    return S0 * cdf(d1) - K * exp(-r * T) * cdf(d2)
