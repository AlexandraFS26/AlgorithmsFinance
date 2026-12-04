"""European call pricing with the task's baseline Monte Carlo algorithm."""

from __future__ import annotations

from collections.abc import Iterable
from math import exp, log, sqrt
from statistics import NormalDist


_STANDARD_NORMAL = NormalDist()


def _validate_market_inputs(S0: float, K: float, sigma: float, T: float) -> None:
    """Reject the non-positive market inputs prohibited by the task."""
    if S0 <= 0 or K <= 0 or sigma <= 0 or T <= 0:
        raise ValueError("S0, K, sigma, and T must be positive")


def black_scholes_call(
    S0: float, K: float, r: float, sigma: float, T: float
) -> float:
    """Return the call price in O(1) time and O(1) auxiliary memory."""
    _validate_market_inputs(S0, K, sigma, T)
    volatility_scale = sigma * sqrt(T)
    d1 = (log(S0 / K) + (r + 0.5 * sigma**2) * T) / volatility_scale
    d2 = d1 - volatility_scale
    discounted_strike = K * exp(-r * T)
    return S0 * _STANDARD_NORMAL.cdf(d1) - discounted_strike * _STANDARD_NORMAL.cdf(d2)


def price_call_mc(
    S0: float,
    K: float,
    r: float,
    sigma: float,
    T: float,
    draws: Iterable[float],
) -> tuple[float, float]:
    """Estimate a call in O(m) time and O(1) memory using running sums."""
    _validate_market_inputs(S0, K, sigma, T)
    drift = (r - 0.5 * sigma**2) * T
    diffusion_scale = sigma * sqrt(T)
    discount_factor = exp(-r * T)
    count = 0
    payoff_sum = 0.0
    payoff_square_sum = 0.0

    for draw in draws:
        terminal_price = S0 * exp(drift + diffusion_scale * draw)
        discounted_payoff = discount_factor * max(terminal_price - K, 0.0)
        count += 1
        payoff_sum += discounted_payoff
        payoff_square_sum += discounted_payoff**2

    if count < 2:
        raise ValueError("at least two draws are required")

    estimate = payoff_sum / count
    variance_numerator = payoff_square_sum - count * estimate**2
    sample_variance = max(variance_numerator / (count - 1), 0.0)
    standard_error = sqrt(sample_variance / count)
    return estimate, standard_error


def price_call_mc_welford(
    S0: float,
    K: float,
    r: float,
    sigma: float,
    T: float,
    draws: Iterable[float],
) -> tuple[float, float]:
    """Estimate a call in O(m) time and O(1) memory using Welford updates."""
    _validate_market_inputs(S0, K, sigma, T)
    drift = (r - 0.5 * sigma**2) * T
    diffusion_scale = sigma * sqrt(T)
    discount_factor = exp(-r * T)
    count = 0
    estimate = 0.0
    squared_deviation_sum = 0.0

    for draw in draws:
        terminal_price = S0 * exp(drift + diffusion_scale * draw)
        discounted_payoff = discount_factor * max(terminal_price - K, 0.0)
        count += 1
        deviation = discounted_payoff - estimate
        estimate += deviation / count
        squared_deviation_sum += deviation * (discounted_payoff - estimate)

    if count < 2:
        raise ValueError("at least two draws are required")

    sample_variance = max(squared_deviation_sum / (count - 1), 0.0)
    standard_error = sqrt(sample_variance / count)
    return estimate, standard_error

