from math import exp, log, sqrt
from statistics import NormalDist


def price_call_mc(S0, K, r, sigma, T, draws):
    """Return the call price and standard error using running sums."""
    if min(S0, K, sigma, T) <= 0:
        raise ValueError("S0, K, sigma, and T must be positive")

    rate_time = r * T
    discount = exp(-rate_time)
    drift = rate_time - 0.5 * (sigma * sigma) * T
    scale = sigma * sqrt(T)
    m = 0
    total = sum_squares = 0.0
    for m, z in enumerate(draws, 1):
        intrinsic = S0 * exp(drift + scale * z) - K
        if intrinsic > 0.0:
            payoff = discount * intrinsic
            total += payoff
            sum_squares += payoff * payoff

    if m < 2:
        raise ValueError("at least two draws are required")

    estimate = total / m
    # Roundoff can make the centered sum of squares slightly negative.
    centered_squares = max(0.0, sum_squares - total * estimate)
    standard_error = sqrt(centered_squares / (m * (m - 1)))
    return estimate, standard_error


def black_scholes_call(S0, K, r, sigma, T):
    """Return the Black-Scholes price of a European call."""
    rate_time = r * T
    scale = sigma * sqrt(T)
    d1 = (log(S0 / K) + rate_time + 0.5 * scale * scale) / scale
    d2 = d1 - scale
    cdf = NormalDist().cdf
    return S0 * cdf(d1) - K * exp(-rate_time) * cdf(d2)


def price_call_mc_welford(S0, K, r, sigma, T, draws):
    """Price a call with a centered variance update to avoid cancellation."""
    if min(S0, K, sigma, T) <= 0:
        raise ValueError("S0, K, sigma, and T must be positive")

    rate_time = r * T
    discount = exp(-rate_time)
    drift = rate_time - 0.5 * (sigma * sigma) * T
    scale = sigma * sqrt(T)
    m = 0
    estimate = centered_squares = 0.0
    for m, z in enumerate(draws, 1):
        intrinsic = S0 * exp(drift + scale * z) - K
        payoff = discount * intrinsic if intrinsic > 0.0 else 0.0
        delta = payoff - estimate
        estimate += delta / m
        centered_squares += delta * (payoff - estimate)

    if m < 2:
        raise ValueError("at least two draws are required")

    standard_error = sqrt(centered_squares / (m * (m - 1)))
    return estimate, standard_error
