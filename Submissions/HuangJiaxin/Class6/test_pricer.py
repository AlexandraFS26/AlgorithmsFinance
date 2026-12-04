"""Tests for the Monte Carlo call pricer. Run: python -m unittest -v

Expected values were found independently of the code under test: the trace and
Black-Scholes values from the Class 6 slides (checked by hand), the seven-zero
value from the closed form e^(-rT) (S0 e^((r - sigma^2/2) T) - K).
"""
import unittest
from math import sqrt

from draws import grid_draws, normal_draws
from pricer import (black_scholes_call, price_call_mc, price_call_mc_sums,
                    price_call_mc_welford)

CASE = (100.0, 100.0, 0.04, 0.20, 1.0)  # S0, K, r, sigma, T
BS_PRICE = 9.9251
PRICERS = [price_call_mc_sums, price_call_mc_welford, price_call_mc]


class TestBlackScholes(unittest.TestCase):
    def test_running_case(self):
        self.assertAlmostEqual(black_scholes_call(*CASE), BS_PRICE, delta=1e-4)


class TestPricer(unittest.TestCase):
    def test_slide_trace(self):
        for price in PRICERS:
            with self.subTest(price.__name__):
                est, se = price(*CASE, [0.5, -1.0, 1.5, 0.0, -0.5])
                self.assertAlmostEqual(est, 10.0849, delta=1e-4)
                self.assertAlmostEqual(se, 6.9217, delta=1e-4)

    def test_seven_zero_draws(self):
        for price in PRICERS:
            with self.subTest(price.__name__):
                est, se = price(*CASE, [0.0] * 7)
                self.assertAlmostEqual(est, 1.9409, delta=1e-4)
                self.assertEqual(se, 0.0)

    def test_strike_above_every_terminal_price(self):
        # all seven paths end at 102.02 < 109
        for price in PRICERS:
            with self.subTest(price.__name__):
                self.assertEqual(price(100.0, 109.0, 0.04, 0.20, 1.0, [0.0] * 7), (0.0, 0.0))

    def test_invalid_inputs_raise(self):
        bad = [
            (CASE, [0.5]),                           # one draw
            (CASE, []),                              # no draws
            ((100.0, 100.0, 0.04, 0.0, 1.0), [0.5, -0.5]),   # sigma = 0
            ((0.0, 100.0, 0.04, 0.20, 1.0), [0.5, -0.5]),    # S0 = 0
            ((100.0, -1.0, 0.04, 0.20, 1.0), [0.5, -0.5]),   # K < 0
            ((100.0, 100.0, 0.04, 0.20, 0.0), [0.5, -0.5]),  # T = 0
        ]
        for price in PRICERS:
            for args, draws in bad:
                with self.subTest(price.__name__, args=args, m=len(draws)):
                    with self.assertRaises(ValueError):
                        price(*args, draws)

    def test_same_seed_same_result(self):
        for price in PRICERS:
            with self.subTest(price.__name__):
                self.assertEqual(price(*CASE, normal_draws(1000, 7)),
                                 price(*CASE, normal_draws(1000, 7)))

    def test_generator_and_list_agree(self):
        for price in PRICERS:
            with self.subTest(price.__name__):
                self.assertEqual(price(*CASE, normal_draws(1000, 3)),
                                 price(*CASE, list(normal_draws(1000, 3))))

    def test_coverage_of_95_percent_intervals(self):
        # 200 independent intervals, each covering with probability ~0.95:
        # count ~ Binomial(200, 0.95), mean 190, sd 3.1; 184..196 is about +-2 sd.
        for price in PRICERS:
            with self.subTest(price.__name__):
                hits = 0
                for seed in range(1, 201):
                    est, se = price(*CASE, normal_draws(1000, seed))
                    hits += abs(est - BS_PRICE) <= 1.96 * se
                self.assertTrue(184 <= hits <= 196, hits)


class TestLargePayoffSmallSpread(unittest.TestCase):
    """New case after the revision: payoffs near 1e8 that differ by about 10.

    With r = 0 and tiny sigma, Y ~ S0 (1 + sigma Z) - K, so the standard error is
    S0 * sigma * sd(Z) / sqrt(5). By hand for the slide trace: the Z deviations
    from their mean 0.1 are 0.4, -1.1, 1.4, -0.1, -0.6; squares sum to 3.7;
    sd(Z) = sqrt(3.7 / 4) = 0.96177; SE = 10 * 0.96177 / sqrt(5) = 4.3012.
    """
    ARGS = (1e8, 1.0, 0.0, 1e-7, 1.0)
    Z = [0.5, -1.0, 1.5, 0.0, -0.5]

    def test_welford_versions(self):
        for price in (price_call_mc_welford, price_call_mc):
            with self.subTest(price.__name__):
                self.assertAlmostEqual(price(*self.ARGS, self.Z)[1], 4.3012, delta=1e-3)

    @unittest.expectedFailure  # s2 - m C^2 loses digits: it returns 4.2895
    def test_two_sums(self):
        self.assertAlmostEqual(price_call_mc_sums(*self.ARGS, self.Z)[1], 4.3012, delta=1e-3)


class TestSkippedZeroPayoffs(unittest.TestCase):
    """Version 3 skips draws with payoff 0 and merges them at the end."""

    def test_all_draws_below_the_strike(self):
        # Z = -1 and -2: S_T = 83.5 and 68.4 < 100, so every payoff is 0
        self.assertEqual(price_call_mc(*CASE, [-1.0, -2.0]), (0.0, 0.0))

    def test_same_as_welford_on_random_draws(self):
        # The merge formula must reproduce the plain Welford result.
        z = list(normal_draws(10_000, 5))
        for a, b in zip(price_call_mc(*CASE, z), price_call_mc_welford(*CASE, z)):
            self.assertAlmostEqual(a, b, delta=1e-9)


class TestDraws(unittest.TestCase):
    N = 100_000

    def test_normal_draws_moments(self):
        z = list(normal_draws(self.N, 42))
        self.assertEqual(len(z), self.N)
        mean = sum(z) / self.N
        var = sum((x - mean) ** 2 for x in z) / (self.N - 1)
        share = sum(x < 1.96 for x in z) / self.N
        # Tolerances are 4 standard errors of each statistic for N(0, 1) draws:
        # mean sd 1/sqrt(N) = 0.0032; variance sd sqrt(2/N) = 0.0045;
        # share sd sqrt(0.975 * 0.025 / N) = 0.00049.
        self.assertAlmostEqual(mean, 0.0, delta=4 / sqrt(self.N))
        self.assertAlmostEqual(var, 1.0, delta=4 * sqrt(2 / self.N))
        self.assertAlmostEqual(share, 0.975, delta=4 * sqrt(0.975 * 0.025 / self.N))

    def test_grid_draws_are_symmetric_quantiles(self):
        z = list(grid_draws(4))  # quantiles at 1/8, 3/8, 5/8, 7/8
        self.assertEqual(len(z), 4)
        self.assertAlmostEqual(z[0], -z[3], delta=1e-12)
        self.assertAlmostEqual(z[1], -z[2], delta=1e-12)
        self.assertAlmostEqual(z[3], 1.1503, delta=1e-4)  # table value of inv_cdf(0.875)


if __name__ == "__main__":
    unittest.main()
