"""Hand-checkable midpoint quantiles and finite grid endpoints."""

from math import isfinite
import unittest

from draws import grid_draws


class TestGridDraws(unittest.TestCase):
    def test_single_midpoint_is_zero(self):
        self.assertEqual(list(grid_draws(1)), [0.0])

    def test_four_midpoint_quantiles(self):
        expected = (-1.150349380376, -0.318639363964,
                    0.318639363964, 1.150349380376)
        actual = list(grid_draws(4))
        self.assertEqual(len(actual), 4)
        for observed, known in zip(actual, expected):
            self.assertAlmostEqual(observed, known, delta=1e-12)

    def test_grid_is_finite_ordered_and_symmetric(self):
        sample = list(grid_draws(1_000))
        self.assertEqual(len(sample), 1_000)
        self.assertTrue(all(isfinite(z) for z in sample))
        self.assertEqual(sample, sorted(sample))
        for low, high in zip(sample, reversed(sample)):
            self.assertAlmostEqual(low, -high, delta=1e-12)
