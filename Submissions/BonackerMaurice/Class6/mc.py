"""Monte Carlo price of a European call on synthetic draws (Class 6 lab), standard library only."""
from itertools import islice
from math import exp, log, sqrt
from random import Random
from statistics import NormalDist

N = NormalDist()


def normal_draws(m, seed):
    """m standard normal draws by inversion. random() never returns -1.0, so the stream is endless;
    filter drops u = 0, where inv_cdf is undefined (the same as drawing again)."""
    return islice(map(N.inv_cdf, filter(None, iter(Random(seed).random, -1.0))), m)


def grid_draws(m):
    """Yield Z_i = inv_cdf((i - 1/2)/m), i = 1..m: the midpoints of m equal-probability bins."""
    inv = N.inv_cdf
    for i in range(1, m + 1):
        yield inv((i - 0.5) / m)


def black_scholes_call(S0, K, r, sigma, T):
    vol = sigma * sqrt(T)
    d1 = (log(S0 / K) + (r + sigma * sigma / 2) * T) / vol
    return S0 * N.cdf(d1) - K * exp(-r * T) * N.cdf(d1 - vol)


def _check_mu_vol(S0, K, r, sigma, T):
    """Raise ValueError unless S0, K, sigma, T > 0; return (mu, vol) with S_T = exp(mu + vol * z)."""
    if min(S0, K, sigma, T) <= 0:
        raise ValueError("S0, K, sigma and T must be positive")
    return log(S0) + (r - sigma * sigma / 2) * T, sigma * sqrt(T)


def price_call_mc_sums(S0, K, r, sigma, T, draws):
    """One pass with running sums s, s2 of the undiscounted payoff; discount once at the end."""
    mu, vol = _check_mu_vol(S0, K, r, sigma, T)
    zstar = (log(K) - mu) / vol  # no exp for worthless paths; max() covers rounding just above zstar
    e = exp
    m, s, s2 = 0, 0.0, 0.0
    for z in draws:
        y = max(e(mu + vol * z) - K, 0.0) if z > zstar else 0.0
        if y > 0:
            s += y
            s2 += y * y
        m += 1
    if m < 2:
        raise ValueError("need at least two draws")
    mean = s / m
    # Equal payoffs make s2 - m*mean^2 a cancellation that rounding can push below 0.
    var = max(s2 - m * mean * mean, 0.0) / (m - 1)
    disc = exp(-r * T)
    return disc * mean, disc * sqrt(var / m)


def price_call_mc_welford(S0, K, r, sigma, T, draws):
    """Welford's update of mean and M = sum of squared deviations; no cancellation, so M >= 0."""
    mu, vol = _check_mu_vol(S0, K, r, sigma, T)
    zstar = (log(K) - mu) / vol
    e = exp
    k, mean, M = 0, 0.0, 0.0
    for z in draws:
        y = max(e(mu + vol * z) - K, 0.0) if z > zstar else 0.0
        k += 1
        d = y - mean
        mean += d / k
        M += d * (y - mean)
    if k < 2:
        raise ValueError("need at least two draws")
    disc = exp(-r * T)
    return disc * mean, disc * sqrt(M / (k - 1) / k)


price_call_mc = price_call_mc_welford  # the slides' name; the revised version is the default
