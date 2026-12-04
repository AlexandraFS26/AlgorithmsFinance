"""Discounted European call payoffs with two variance algorithms."""
from math import erf, exp, expm1, log, sqrt, ulp


def black_scholes_call(S0, K, r, sigma, T):
    if S0 <= 0 or K <= 0 or sigma <= 0 or T <= 0:
        raise ValueError('S0, K, sigma and T must be positive')
    b = sigma * sqrt(T)
    d1 = (log(S0 / K) + (r + sigma * sigma / 2) * T) / b
    d2 = d1 - b
    return S0 * (1 + erf(d1 / sqrt(2))) / 2 - K * exp(-r * T) * (1 + erf(d2 / sqrt(2))) / 2


def price_call_mc_sums(S0, K, r, sigma, T, draws):
    if S0 <= 0 or K <= 0 or sigma <= 0 or T <= 0:
        raise ValueError('S0, K, sigma and T must be positive')
    h = log(S0 / K) + (r - sigma * sigma / 2) * T
    b = sigma * sqrt(T)
    kd = K * exp(-r * T)
    payoff_exp = expm1
    m = 0
    total = squares = 0.0
    for z in draws:
        x = h + b * z
        y = kd * payoff_exp(x) if x > 0.0 else 0.0
        m += 1
        total += y
        squares += y * y
    if m < 2:
        raise ValueError('At least two draws are required')
    mean = total / m
    # Cancellation can leave either sign for a mathematically zero variance.
    variance_sum = squares - total * mean
    if abs(variance_sum) <= 8 * ulp(max(squares, total * mean)):
        variance_sum = 0.0
    variance_sum = max(0.0, variance_sum)
    return mean, sqrt(variance_sum / (m - 1) / m)


def price_call_mc(S0, K, r, sigma, T, draws):
    if S0 <= 0 or K <= 0 or sigma <= 0 or T <= 0:
        raise ValueError('S0, K, sigma and T must be positive')
    h = log(S0 / K) + (r - sigma * sigma / 2) * T
    b = sigma * sqrt(T)
    kd = K * exp(-r * T)
    payoff_exp = expm1
    m = 0
    mean = variance_sum = 0.0
    for z in draws:
        x = h + b * z
        m += 1
        if x > 0.0:
            y = kd * payoff_exp(x)
            delta = y - mean
            mean += delta / m
            variance_sum += delta * (y - mean)
        else:
            # Welford with y=0: delta=-old_mean and delta*(y-new_mean)
            # becomes -delta*new_mean. Keep the zero payoff in the count.
            delta = -mean
            mean += delta / m
            variance_sum -= delta * mean
    if m < 2:
        raise ValueError('At least two draws are required')
    return mean, sqrt(variance_sum / (m - 1) / m)
