from math import sqrt
from pathlib import Path
from statistics import mean, variance
import sys
from unittest import TestCase


sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "02_data"))


RUNNING_CASE = (100, 100, 0.04, 0.20, 1)
REFERENCE_PRICE = 9.9251


class PriceCallMCTests(TestCase):
    def setUp(self):
        from price_call_mc import price_call_mc

        self.price = price_call_mc

    def test_five_draw_trace(self):
        draws = iter((0.5, -1.0, 1.5, 0.0, -0.5))
        estimate, standard_error = self.price(*RUNNING_CASE, draws)
        self.assertAlmostEqual(estimate, 10.0849, delta=0.0001)
        self.assertAlmostEqual(standard_error, 6.9217, delta=0.0001)

    def test_seven_identical_draws(self):
        estimate, standard_error = self.price(*RUNNING_CASE, [0.0] * 7)
        self.assertAlmostEqual(estimate, 1.9409, delta=0.0001)
        self.assertEqual(standard_error, 0.0)

    def test_high_strike(self):
        draws = (0.5, -1.0, 1.5, 0.0, -0.5)
        self.assertEqual(self.price(100, 10**9, 0.04, 0.20, 1, draws), (0.0, 0.0))

    def test_requires_two_draws(self):
        for draws in ([], [0.0]):
            with self.subTest(draws=draws), self.assertRaises(ValueError):
                self.price(*RUNNING_CASE, draws)

    def test_requires_positive_stock_strike_volatility_and_expiry(self):
        for index, name in ((0, "S0"), (1, "K"), (3, "sigma"), (4, "T")):
            for invalid in (0, -1):
                parameters = list(RUNNING_CASE)
                parameters[index] = invalid
                with self.subTest(parameter=name, value=invalid):
                    with self.assertRaises(ValueError):
                        self.price(*parameters, [0.0, 1.0])


class SimulationTests(TestCase):
    def test_seed_reproduces_draws_and_price(self):
        from draws import normal_draws
        from price_call_mc import price_call_mc

        first = list(normal_draws(20, seed=42))
        second = list(normal_draws(20, seed=42))
        self.assertListEqual(first, second)
        self.assertEqual(
            price_call_mc(*RUNNING_CASE, first),
            price_call_mc(*RUNNING_CASE, second),
        )

    def test_normal_draw_distribution(self):
        from draws import normal_draws

        m = 100_000
        draws = list(normal_draws(m, seed=42))
        self.assertEqual(len(draws), m)
        # Allow four sampling standard deviations for each statistic.
        self.assertAlmostEqual(mean(draws), 0.0, delta=4 / sqrt(m))
        self.assertAlmostEqual(variance(draws), 1.0, delta=4 * sqrt(2 / (m - 1)))
        proportion = sum(draw < 1.96 for draw in draws) / m
        self.assertAlmostEqual(
            proportion, 0.975, delta=4 * sqrt(0.975 * 0.025 / m)
        )

    def test_black_scholes_reference(self):
        from price_call_mc import black_scholes_call

        self.assertAlmostEqual(
            black_scholes_call(*RUNNING_CASE), REFERENCE_PRICE, delta=0.0001
        )

    def test_95_percent_confidence_interval_coverage(self):
        from draws import normal_draws
        from price_call_mc import price_call_mc

        covered = 0
        for seed in range(1, 201):
            estimate, standard_error = price_call_mc(
                *RUNNING_CASE, normal_draws(1_000, seed)
            )
            covered += abs(estimate - REFERENCE_PRICE) <= 1.96 * standard_error

        self.assertIn(covered, range(184, 197))
