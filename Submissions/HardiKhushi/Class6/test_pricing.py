"""Run from this folder: python3 -B -m unittest -v."""

import statistics
import unittest
from unittest.mock import patch

from data_generator import grid_draws, normal_draws
from pricing import black_scholes_call, price_call_mc, price_call_mc_sums


PARAMS = (100, 100, 0.04, 0.20, 1)
TRACE = (0.5, -1, 1.5, 0, -0.5)
PRICERS = (price_call_mc_sums, price_call_mc)


class PricingTests(unittest.TestCase):
    def test_five_draw_trace(self):
        for pricer in PRICERS:
            with self.subTest(pricer=pricer.__name__):
                estimate, error = pricer(*PARAMS, TRACE)
                self.assertAlmostEqual(estimate, 10.0849, delta=1e-4)
                self.assertAlmostEqual(error, 6.9217, delta=1e-4)

    def test_seven_identical_draws(self):
        for pricer in PRICERS:
            with self.subTest(pricer=pricer.__name__):
                estimate, error = pricer(*PARAMS, [0.0] * 7)
                self.assertAlmostEqual(estimate, 1.9409234154432042, delta=1e-12)
                # The sums version can retain tiny variance roundoff.
                self.assertAlmostEqual(error, 0.0, delta=1e-7)

    def test_welford_small_variation_large_payoffs(self):
        # Independent 60-digit Decimal reference; allow float payoff roundoff.
        estimate, error = price_call_mc(100_000_000, 1, 0.5, 1, 1,
                                       (-1e-8, 0.0, 1e-8))
        self.assertAlmostEqual(estimate, 60653065.364732685, delta=2e-8)
        self.assertAlmostEqual(error, 0.3501806396568502, delta=1e-8)

    def test_large_strike(self):
        for pricer in PRICERS:
            with self.subTest(pricer=pricer.__name__):
                self.assertEqual(pricer(100, 10**9, 0.04, 0.20, 1, TRACE),
                                 (0.0, 0.0))

    def test_too_few_draws(self):
        for pricer in PRICERS:
            for draws in ([], [0.0]):
                with self.subTest(pricer=pricer.__name__, m=len(draws)):
                    with self.assertRaises(ValueError):
                        pricer(*PARAMS, iter(draws))

    def test_nonpositive_parameters(self):
        for pricer in PRICERS:
            for index in (0, 1, 3, 4):
                for value in (0, -1):
                    params = list(PARAMS)
                    params[index] = value
                    with self.subTest(pricer=pricer.__name__,
                                      parameter=index, value=value):
                        with self.assertRaises(ValueError):
                            pricer(*params, TRACE)

    def test_generator_input(self):
        for pricer in PRICERS:
            with self.subTest(pricer=pricer.__name__):
                estimate, error = pricer(*PARAMS, (z for z in TRACE))
                self.assertAlmostEqual(estimate, 10.0849, delta=1e-4)
                self.assertAlmostEqual(error, 6.9217, delta=1e-4)

    def test_nonpositive_interest_rates_are_allowed(self):
        for pricer in PRICERS:
            for rate in (0.0, -0.01):
                with self.subTest(pricer=pricer.__name__, rate=rate):
                    self.assertEqual(pricer(100, 100, rate, 0.20, 1,
                                            [0.0] * 7), (0.0, 0.0))

    def test_black_scholes(self):
        self.assertAlmostEqual(black_scholes_call(*PARAMS), 9.9251, delta=1e-4)

    def test_inverse_transform_and_zero_redraw(self):
        # Known normal quantiles; a zero uniform must not consume a draw.
        with patch("random.Random") as generator:
            generator.return_value.random.side_effect = [0.0, 0.5, 0.975, 0.025]
            draws = list(normal_draws(3, 42))
        self.assertEqual(len(draws), 3)
        for actual, expected in zip(draws, (0.0, 1.959963984540054,
                                           -1.959963984540054)):
            self.assertAlmostEqual(actual, expected, delta=1e-12)

    def test_same_seed_same_result(self):
        first = list(normal_draws(100, 42))
        second = list(normal_draws(100, 42))
        self.assertEqual(first, second)
        for pricer in PRICERS:
            with self.subTest(pricer=pricer.__name__):
                self.assertEqual(pricer(*PARAMS, iter(first)),
                                 pricer(*PARAMS, iter(second)))

    def test_grid_midpoints(self):
        self.assertEqual(list(grid_draws(1)), [0.0])
        # Known normal quantiles at 1/8, 3/8, 5/8 and 7/8.
        expected = (-1.150349380376008, -0.31863936396437514,
                    0.31863936396437514, 1.150349380376008)
        draws = list(grid_draws(4))
        self.assertEqual(len(draws), 4)
        for actual, reference in zip(draws, expected):
            self.assertAlmostEqual(actual, reference, delta=1e-12)

    def test_normal_distribution(self):
        draws = list(normal_draws(100_000, 42))
        self.assertEqual(len(draws), 100_000)
        # About five sampling standard errors for n = 100,000:
        # 1/sqrt(n), sqrt(2/(n-1)), sqrt(0.975*0.025/n).
        self.assertAlmostEqual(statistics.mean(draws), 0.0, delta=0.016)
        self.assertAlmostEqual(statistics.variance(draws), 1.0, delta=0.023)
        share = sum(z < 1.96 for z in draws) / len(draws)
        self.assertAlmostEqual(share, 0.975, delta=0.0025)

    def test_coverage(self):
        for pricer in PRICERS:
            with self.subTest(pricer=pricer.__name__):
                covered = 0
                for seed in range(1, 201):
                    estimate, error = pricer(*PARAMS, normal_draws(1_000, seed))
                    covered += estimate - 1.96 * error <= 9.9251 <= estimate + 1.96 * error
                self.assertTrue(184 <= covered <= 196, covered)


if __name__ == "__main__":
    unittest.main()
