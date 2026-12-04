"""Independent expected results for Class 6."""

import unittest
from math import exp, sqrt
from statistics import mean, stdev, variance
from unittest.mock import patch

from draws import grid_draws, normal_draws
from price_call_mc import black_scholes_call, price_call_mc, price_call_mc_welford


PARAMETERS = (100, 100, 0.04, 0.20, 1)
TRACE = (0.5, -1.0, 1.5, 0.0, -0.5)
PRICERS = (price_call_mc, price_call_mc_welford)


class PricingTests(unittest.TestCase):
    def test_slide_trace_from_one_pass_iterable(self):
        # Discounted payoffs, rounded: 12.2498, 0, 36.2340, 1.9409, 0.
        for price in PRICERS:
            with self.subTest(pricer=price.__name__):
                estimate, se = price(*PARAMETERS, iter(TRACE))
                self.assertAlmostEqual(estimate, 10.0849, delta=1e-4)
                self.assertAlmostEqual(se, 6.9217, delta=1e-4)

    def test_identical_draws(self):
        for price in PRICERS:
            for count in (7, 21):
                with self.subTest(pricer=price.__name__, count=count):
                    estimate, se = price(*PARAMETERS, iter([0.0] * count))
                    self.assertAlmostEqual(estimate, 1.9409, delta=1e-4)
                    self.assertEqual(se, 0.0)

    def test_huge_strike_has_no_payoff(self):
        for price in PRICERS:
            with self.subTest(pricer=price.__name__):
                self.assertEqual(price(100, 10**9, 0.04, 0.20, 1, TRACE), (0.0, 0.0))

    def test_too_few_draws(self):
        for price in PRICERS:
            for draws in ((), (0.0,)):
                with self.subTest(pricer=price.__name__, draws=draws):
                    with self.assertRaises(ValueError):
                        price(*PARAMETERS, iter(draws))

    def test_nonpositive_parameters(self):
        for price in PRICERS:
            for index in (0, 1, 3, 4):
                for value in (0, -1):
                    parameters = list(PARAMETERS)
                    parameters[index] = value
                    with self.subTest(pricer=price.__name__, index=index, value=value):
                        with self.assertRaises(ValueError):
                            price(*parameters, TRACE)

    def test_negative_rate_with_four_year_maturity(self):
        # The discounted payoffs are zero and 33.63169901435689.
        expected = 16.815849507178445
        for price in PRICERS:
            with self.subTest(pricer=price.__name__):
                estimate, se = price(100, 100, -0.01, 0.20, 4, iter((0.0, 1.0)))
                self.assertAlmostEqual(estimate, expected, delta=1e-12)
                self.assertAlmostEqual(se, expected, delta=1e-12)

    def test_coverage(self):
        for price in PRICERS:
            with self.subTest(pricer=price.__name__):
                count = 0
                for seed in range(1, 201):
                    estimate, se = price(*PARAMETERS, normal_draws(1_000, seed))
                    count += abs(estimate - 9.9251) <= 1.96 * se
                self.assertTrue(184 <= count <= 196, f"coverage was {count}/200")

    def test_nearly_equal_payoffs_retain_nonzero_standard_error(self):
        draws = (1.0, 1.0 + 1e-9, 1.0 - 1e-9)
        payoffs = [exp(-0.04) * (100 * exp(0.02 + 0.20 * z) - 100) for z in draws]
        expected = stdev(payoffs) / sqrt(len(draws))
        _, se = price_call_mc_welford(*PARAMETERS, iter(draws))
        self.assertAlmostEqual(se, expected, delta=1e-13)


class ReferenceTests(unittest.TestCase):
    def test_black_scholes(self):
        # With d1 = 0.3 and d2 = 0.1, the reference is 9.925053717274437.
        self.assertAlmostEqual(black_scholes_call(*PARAMETERS), 9.9251, delta=1e-4)

    def test_same_seed(self):
        first = list(normal_draws(8, 42))
        self.assertEqual(len(first), 8)
        self.assertEqual(first, list(normal_draws(8, 42)))
        self.assertAlmostEqual(first[0], 0.35692707086842007, delta=1e-12)

    def test_zero_uniform_is_redrawn(self):
        with patch("draws.Random") as random_type:
            uniform = random_type.return_value.random
            uniform.side_effect = [0.0, 0.0, 0.5, 0.5]
            self.assertEqual(list(normal_draws(2, 42)), [0.0, 0.0])
        self.assertEqual(uniform.call_count, 4)

    def test_normal_sample(self):
        size = 100_000
        draws = list(normal_draws(size, 42))
        self.assertEqual(len(draws), size)
        # Six sampling SDs for the normal mean and variance and the binomial share.
        self.assertAlmostEqual(mean(draws), 0.0, delta=6 / sqrt(size))
        self.assertAlmostEqual(variance(draws), 1.0, delta=6 * sqrt(2 / (size - 1)))
        share = sum(z < 1.96 for z in draws) / size
        self.assertAlmostEqual(share, 0.975, delta=6 * sqrt(0.975 * 0.025 / size))

    def test_grid_midpoints(self):
        self.assertEqual(list(grid_draws(1)), [0.0])
        points = list(grid_draws(2))
        self.assertEqual(len(points), 2)
        self.assertAlmostEqual(points[0], -0.6744897502, delta=1e-10)
        self.assertAlmostEqual(points[1], 0.6744897502, delta=1e-10)
