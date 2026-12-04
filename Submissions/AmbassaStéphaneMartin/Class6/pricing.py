"""European call pricing with Monte Carlo and the Black-Scholes formula."""

from math import exp, log, sqrt
from statistics import NormalDist


def price_call_mc(S0, K, r, sigma, T, draws):
    """Original two-sum version: return (estimate, standard error)."""
    if S0 <= 0 or K <= 0 or sigma <= 0 or T <= 0:
        raise ValueError("S0, K, sigma and T must be positive")

    drift = (r - 0.5 * sigma * sigma) * T
    volatility = sigma * sqrt(T)
    discount = exp(-r * T)
    total = total_squared = 0.0
    m = 0
    for m, z in enumerate(draws, 1):
        terminal_price = S0 * exp(drift + volatility * z)
        payoff = discount * (terminal_price - K) if terminal_price > K else 0.0
        total += payoff
        total_squared += payoff * payoff

    if m < 2:
        raise ValueError("At least two draws are required")
    estimate = total / m
    # Subtraction can give a tiny negative value for identical payoffs.
    squared_deviations = max(0.0, total_squared - m * estimate * estimate)
    standard_error = sqrt(squared_deviations / (m * (m - 1)))
    return estimate, standard_error


def price_call_mc_welford(S0, K, r, sigma, T, draws):
    """Revised version: update variance without subtracting large sums."""
    if S0 <= 0 or K <= 0 or sigma <= 0 or T <= 0:
        raise ValueError("S0, K, sigma and T must be positive")

    drift = (r - 0.5 * sigma * sigma) * T
    volatility = sigma * sqrt(T)
    discount = exp(-r * T)
    mean = squared_deviations = 0.0
    m = 0
    for m, z in enumerate(draws, 1):
        terminal_price = S0 * exp(drift + volatility * z)
        payoff = discount * (terminal_price - K) if terminal_price > K else 0.0
        delta = payoff - mean
        mean += delta / m
        squared_deviations += delta * (payoff - mean)

    if m < 2:
        raise ValueError("At least two draws are required")
    return mean, sqrt(max(0.0, squared_deviations) / (m * (m - 1)))


def black_scholes_call(S0, K, r, sigma, T):
    """Return the European call price under Black-Scholes."""
    if S0 <= 0 or K <= 0 or sigma <= 0 or T <= 0:
        raise ValueError("S0, K, sigma and T must be positive")

    volatility = sigma * sqrt(T)
    d1 = (log(S0 / K) + (r + 0.5 * sigma * sigma) * T) / volatility
    d2 = d1 - volatility
    cdf = NormalDist().cdf
    return S0 * cdf(d1) - K * exp(-r * T) * cdf(d2)
