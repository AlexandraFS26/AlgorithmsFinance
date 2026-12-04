"""Independent checks shared by both estimator versions."""
import math
import random
import statistics
import unittest
from unittest.mock import patch

from draws import grid_draws, normal_draws
from pricing import black_scholes_call, price_call_mc, price_call_mc_sums

PARAMS = (100, 100, 0.04, 0.20, 1)
PRICERS = (price_call_mc_sums, price_call_mc)


class LabTests(unittest.TestCase):
    def test_hand_trace(self):
        for pricer in PRICERS:
            estimate, se = pricer(*PARAMS, iter((0.5, -1, 1.5, 0, -0.5)))
            self.assertAlmostEqual(estimate, 10.0849, delta=1e-4)
            self.assertAlmostEqual(se, 6.9217, delta=1e-4)

    def test_constant_and_out_of_money(self):
        for pricer in PRICERS:
            estimate, se = pricer(*PARAMS, (0.0 for _ in range(7)))
            self.assertAlmostEqual(estimate, 1.9409234154432042, places=12)
            self.assertEqual(se, 0)
            self.assertEqual(pricer(100, 109, .04, .20, 1, [0] * 7), (0, 0))

    def test_invalid_inputs(self):
        for pricer in PRICERS:
            for draws in ([], [0]):
                with self.assertRaises(ValueError):
                    pricer(*PARAMS, draws)
            for index in (0, 1, 3, 4):
                for invalid in (0, -1):
                    params = list(PARAMS)
                    params[index] = invalid
                    with self.assertRaises(ValueError):
                        pricer(*params, [0, 1])

    def test_black_scholes(self):
        self.assertAlmostEqual(black_scholes_call(*PARAMS), 9.925053717274437, places=11)
        self.assertTrue(math.isfinite(black_scholes_call(100, 100, -.01, .2, 1)))

    def test_seed_and_inversion(self):
        rng = random.Random(42)
        expected = [statistics.NormalDist().inv_cdf(rng.random()) for _ in range(10)]
        self.assertEqual(list(normal_draws(10, 42)), expected)
        for pricer in PRICERS:
            self.assertEqual(pricer(*PARAMS, normal_draws(1000, 42)),
                             pricer(*PARAMS, normal_draws(1000, 42)))
        with patch('draws.random.Random') as factory:
            factory.return_value.random.side_effect = [0.0, 0.5, 0.75]
            self.assertEqual(list(normal_draws(2, 1)),
                             [0.0, statistics.NormalDist().inv_cdf(.75)])

    def test_normal_statistics(self):
        n = 100000
        values = list(normal_draws(n, 42))
        # Five asymptotic standard errors, chosen before running the test.
        self.assertLess(abs(statistics.mean(values)), 5 / math.sqrt(n))
        self.assertLess(abs(statistics.variance(values) - 1), 5 * math.sqrt(2 / (n - 1)))
        share = sum(z < 1.96 for z in values) / n
        self.assertLess(abs(share - .975), 5 * math.sqrt(.975 * .025 / n))

    def test_coverage(self):
        for pricer in PRICERS:
            covered = 0
            for seed in range(1, 201):
                estimate, se = pricer(*PARAMS, normal_draws(1000, seed))
                covered += abs(estimate - 9.9251) <= 1.96 * se
            self.assertGreaterEqual(covered, 184)
            self.assertLessEqual(covered, 196)

    def test_grid_midpoints(self):
        self.assertEqual(list(grid_draws(1)), [0.0])
        expected = [statistics.NormalDist().inv_cdf(p) for p in (.125, .375, .625, .875)]
        self.assertEqual(list(grid_draws(4)), expected)

    def test_independent_payoff_reference(self):
        zs = [-3, -1, -.1, 0, .1, 1, 3] * 5
        ys = [math.exp(-.04) * max(100 * math.exp(.02 + .2 * z) - 100, 0) for z in zs]
        expected = statistics.mean(ys), statistics.stdev(ys) / math.sqrt(len(ys))
        for pricer in PRICERS:
            for actual, reference in zip(pricer(*PARAMS, iter(zs)), expected):
                self.assertAlmostEqual(actual, reference, places=12)


if __name__ == '__main__':
    unittest.main()
