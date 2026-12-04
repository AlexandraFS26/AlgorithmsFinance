"""Tests written before the pricer. Expected values found by hand (README, Hand trace).

Run: python -m unittest -v test_mc
"""

import math
import unittest

from mc import black_scholes_call, grid_draws, normal_draws, price_call_mc, price_call_mc_welford

CASE = (100.0, 100.0, 0.04, 0.20, 1.0)   # S0, K, r, sigma, T
BS = 9.9251
PRICERS = (price_call_mc, price_call_mc_welford)


class TestBlackScholes(unittest.TestCase):
    def test_running_case(self):
        self.assertAlmostEqual(black_scholes_call(*CASE), BS, delta=1e-4)


class TestPricers(unittest.TestCase):
    def test_class6_trace(self):
        # Hand trace: discounted payoffs 12.2498, 0, 36.2340, 1.9409, 0.
        for price in PRICERS:
            with self.subTest(price.__name__):
                est, se = price(*CASE, [0.5, -1.0, 1.5, 0.0, -0.5])
                self.assertAlmostEqual(est, 10.0849, delta=1e-4)
                self.assertAlmostEqual(se, 6.9217, delta=1e-4)

    def test_seven_zero_draws(self):
        # Every payoff equals e^{-rT}(S0 e^{(r - sigma^2/2)T} - K) = 1.9409; spread 0.
        # Rounding can leave s2 - m*C^2 at about 1e-14, so se is 0 within 1e-6.
        for price in PRICERS:
            with self.subTest(price.__name__):
                est, se = price(*CASE, [0.0] * 7)
                self.assertAlmostEqual(est, 1.9409, delta=1e-4)
                self.assertAlmostEqual(se, 0.0, delta=1e-6)

    def test_far_out_of_the_money_is_zero(self):
        for price in PRICERS:
            with self.subTest(price.__name__):
                self.assertEqual(price(100.0, 1e9, 0.04, 0.2, 1.0, normal_draws(100, 1)), (0.0, 0.0))

    def test_invalid_inputs_raise(self):
        bad = [
            (CASE, [0.3]),                              # one draw
            (CASE, []),                                 # no draws
            ((100.0, 100.0, 0.04, 0.0, 1.0), [0.1, 0.2]),   # sigma = 0
            ((0.0, 100.0, 0.04, 0.2, 1.0), [0.1, 0.2]),     # S0 = 0
            ((100.0, -1.0, 0.04, 0.2, 1.0), [0.1, 0.2]),    # K < 0
            ((100.0, 100.0, 0.04, 0.2, 0.0), [0.1, 0.2]),   # T = 0
        ]
        for price in PRICERS:
            for params, draws in bad:
                with self.subTest(price.__name__, params=params, m=len(draws)):
                    with self.assertRaises(ValueError):
                        price(*params, draws)

    def test_same_seed_same_result(self):
        for price in PRICERS:
            with self.subTest(price.__name__):
                a = price(*CASE, normal_draws(1000, 7))
                self.assertEqual(a, price(*CASE, normal_draws(1000, 7)))
                self.assertNotEqual(a, price(*CASE, normal_draws(1000, 8)))

    def test_versions_agree(self):
        draws = list(normal_draws(10_000, 3))
        (e1, s1), (e2, s2) = (p(*CASE, draws) for p in PRICERS)
        self.assertAlmostEqual(e1, e2, delta=1e-9)
        self.assertAlmostEqual(s1, s2, delta=1e-9)

    def test_welford_constant_payoffs_exactly_zero(self):
        # Added with the revision. 100,000 equal payoffs: true variance is 0.
        # Running sums give s2 - m*C^2 = -8.7e-7 here (hidden only by the clamp);
        # Welford never subtracts two large sums, so M stays exactly 0.
        est, se = price_call_mc_welford(*CASE, [0.0] * 100_000)
        self.assertAlmostEqual(est, 1.9409, delta=1e-4)
        self.assertEqual(se, 0.0)

    def test_coverage_of_95_percent_intervals(self):
        # 200 independent intervals, P(cover) ~ 0.95: count ~ Binomial(200, 0.95),
        # sd 3.1, so 184..196 is about +-2 sd around 190.
        for price in PRICERS:
            with self.subTest(price.__name__):
                hits = 0
                for seed in range(1, 201):
                    est, se = price(*CASE, normal_draws(1000, seed))
                    hits += abs(est - BS) <= 1.96 * se
                self.assertTrue(184 <= hits <= 196, hits)


class TestNormalDraws(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.z = list(normal_draws(100_000, 42))

    def test_count_and_repeatable(self):
        self.assertEqual(len(self.z), 100_000)
        self.assertEqual(self.z[:5], list(normal_draws(5, 42)))

    # Tolerances are 4 standard errors of each statistic for n = 1e5 iid N(0,1):
    def test_mean(self):          # se = 1/sqrt(n) = 0.0032
        self.assertAlmostEqual(math.fsum(self.z) / len(self.z), 0.0, delta=0.013)

    def test_variance(self):      # se = sqrt(2/n) = 0.0045
        n = len(self.z)
        mean = math.fsum(self.z) / n
        var = math.fsum((x - mean) ** 2 for x in self.z) / (n - 1)
        self.assertAlmostEqual(var, 1.0, delta=0.018)

    def test_share_below_1_96(self):  # se = sqrt(0.975 * 0.025 / n) = 0.0005
        share = sum(x < 1.96 for x in self.z) / len(self.z)
        self.assertAlmostEqual(share, 0.975, delta=0.002)


class TestGridDraws(unittest.TestCase):
    def test_count_sorted_symmetric(self):
        # u_i = (i - 1/2)/m is symmetric around 1/2, so Z_i = -Z_{m+1-i}.
        z = list(grid_draws(1000))
        self.assertEqual(len(z), 1000)
        self.assertEqual(z, sorted(z))
        for a, b in zip(z, reversed(z)):
            self.assertAlmostEqual(a, -b, delta=1e-12)

    def test_middle_point_of_odd_grid_is_zero(self):
        self.assertAlmostEqual(list(grid_draws(5))[2], 0.0, delta=1e-12)

    def test_unchanged_pricer_accepts_grid(self):
        est, _ = price_call_mc_welford(*CASE, grid_draws(100_000))
        self.assertAlmostEqual(est, BS, delta=0.01)   # grid error is far below 0.01 at m = 1e5


if __name__ == "__main__":
    unittest.main()
