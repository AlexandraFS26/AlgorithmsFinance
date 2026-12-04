"""Small two-pass oracle; no solution imports and no running-sum variance."""

import math


def price(S0, K, r, sigma, T, draws):
    values = [
        math.exp(-r * T)
        * max(S0 * math.exp((r - sigma**2 / 2) * T
                            + sigma * math.sqrt(T) * z) - K, 0.0)
        for z in draws
    ]
    count = len(values)
    mean = math.fsum(values) / count
    variance = math.fsum((value - mean)**2 for value in values) / (count - 1)
    return mean, math.sqrt(variance / count)
