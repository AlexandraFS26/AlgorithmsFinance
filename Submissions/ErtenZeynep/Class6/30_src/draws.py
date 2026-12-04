"""Reproducible synthetic draws for the Monte Carlo pricing task."""

from __future__ import annotations

from collections.abc import Iterator
from random import Random
from statistics import NormalDist


_STANDARD_NORMAL = NormalDist()


def normal_draws(m: int, seed: int) -> Iterator[float]:
    """Yield seeded normal draws in O(m) time and O(1) auxiliary memory."""
    generator = Random(seed)
    for _ in range(m):
        uniform = generator.random()
        while uniform == 0.0:
            uniform = generator.random()
        yield _STANDARD_NORMAL.inv_cdf(uniform)


def grid_draws(m: int) -> Iterator[float]:
    """Yield midpoint-grid normal draws in O(m) time and O(1) memory."""
    for index in range(1, m + 1):
        uniform = (index - 0.5) / m
        yield _STANDARD_NORMAL.inv_cdf(uniform)

