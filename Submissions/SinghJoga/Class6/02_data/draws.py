from random import Random
from statistics import NormalDist


def normal_draws(m, seed):
    """Yield m independent standard-normal draws by inverse transform."""
    uniform = Random(seed).random
    inverse_cdf = NormalDist().inv_cdf
    for _ in range(m):
        u = uniform()
        while u == 0.0:
            u = uniform()
        yield inverse_cdf(u)


def grid_draws(m):
    """Yield standard-normal quantiles at evenly spaced midpoints."""
    inverse_cdf = NormalDist().inv_cdf
    for i in range(m):
        yield inverse_cdf((i + 0.5) / m)
