"""Standard normal draws for the pricer, kept separate from it."""
from random import Random
from statistics import NormalDist

_inv_cdf = NormalDist().inv_cdf


def normal_draws(m, seed):
    """Yield m draws Z = inv_cdf(U), with U from random.Random(seed)."""
    rand = Random(seed).random
    inv_cdf = _inv_cdf
    for _ in range(m):
        u = rand()
        while u == 0.0:  # inv_cdf(0) is undefined; random() can return 0.0
            u = rand()
        yield inv_cdf(u)


def grid_draws(m):
    """Yield Z_i = inv_cdf((i - 1/2) / m) for i = 1, ..., m."""
    inv_cdf = _inv_cdf
    for i in range(m):
        yield inv_cdf((i + 0.5) / m)
