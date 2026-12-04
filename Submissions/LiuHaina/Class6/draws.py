"""Normal draws by inverse CDF; generation stays outside pricing."""
import random
from statistics import NormalDist


def normal_draws(m, seed):
    uniform = random.Random(seed).random
    inverse = NormalDist().inv_cdf
    for _ in range(m):
        u = uniform()
        while u == 0:
            u = uniform()
        yield inverse(u)


def grid_draws(m):
    inverse = NormalDist().inv_cdf
    for i in range(1, m + 1):
        yield inverse((i - 0.5) / m)
