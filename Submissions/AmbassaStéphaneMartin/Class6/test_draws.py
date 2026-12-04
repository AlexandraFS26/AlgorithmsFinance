"""Reproducibility and distribution checks for synthetic draws."""

import random
from statistics import NormalDist, mean, variance
import unittest
from unittest.mock import patch

from draws import normal_draws


class TestNormalDraws(unittest.TestCase):
    def test_requested_number_of_draws(self):
        self.assertEqual(len(list(normal_draws(7, seed=42))), 7)

    def test_same_seed_reproduces_draws(self):
        self.assertEqual(list(normal_draws(20, 42)), list(normal_draws(20, 42)))

    def test_different_seeds_change_draws(self):
        self.assertNotEqual(list(normal_draws(20, 42)), list(normal_draws(20, 43)))

    def test_global_random_state_is_unchanged(self):
        before = random.getstate()
        list(normal_draws(20, 42))
        self.assertEqual(random.getstate(), before)

    def test_inversion_redraws_zero_uniform(self):
        # Phi^-1(0) is undefined; Phi^-1(0.5)=0 and Phi^-1(Phi(1))=1.
        with patch("random.Random") as generator:
            generator.return_value.random.side_effect = [0.0, 0.5, NormalDist().cdf(1)]
            result = list(normal_draws(2, 42))
        self.assertEqual(len(result), 2)
        self.assertAlmostEqual(result[0], 0.0, places=12)
        self.assertAlmostEqual(result[1], 1.0, places=12)

    def test_large_sample_matches_standard_normal(self):
        sample = list(normal_draws(100_000, seed=42))
        # Sampling SEs are about .00316, .00447, and .000494 respectively.
        # These tolerances exceed five SEs; this is a seeded diagnostic,
        # not a proof of normality or a guarantee for every possible seed.
        self.assertAlmostEqual(mean(sample), 0.0, delta=0.016)
        self.assertAlmostEqual(variance(sample), 1.0, delta=0.025)
        below = sum(z < 1.96 for z in sample) / len(sample)
        self.assertAlmostEqual(below, 0.975, delta=0.003)


if __name__ == "__main__":
    unittest.main()
