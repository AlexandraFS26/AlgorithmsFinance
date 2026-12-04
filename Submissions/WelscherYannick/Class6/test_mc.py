import math
import unittest
from statistics import NormalDist, fmean, variance
from unittest import mock

import mc

CASE = (100.0, 100.0, 0.04, 0.2, 1.0)  # S0, K, r, sigma, T
PRICERS = (mc.price_call_mc_sums, mc.price_call_mc)


class TestPricers(unittest.TestCase):
    def test_trace(self):
        # By hand: Y = (12.2498, 0, 36.2340, 1.9409, 0), s = 50.4247, s2 = 1466.7295,
        # C = s/5 = 10.0849, SE = sqrt((s2 - 5 C^2) / 4 / 5) = 6.9217.
        for price in PRICERS:
            with self.subTest(price.__name__):
                est, se = price(*CASE, [0.5, -1, 1.5, 0, -0.5])
                self.assertAlmostEqual(est, 10.0849, delta=1e-4)
                self.assertAlmostEqual(se, 6.9217, delta=1e-4)

    def test_seven_zero_draws(self):
        # By hand: e^-0.04 (100 e^0.02 - 100) = 0.960789 * 2.020134 = 1.9409, all Y equal.
        for price in PRICERS:
            with self.subTest(price.__name__):
                est, se = price(*CASE, [0.0] * 7)
                self.assertAlmostEqual(est, 1.9409, delta=1e-4)
                self.assertEqual(se, 0.0)

    def test_far_out_of_the_money(self):
        for price in PRICERS:
            with self.subTest(price.__name__):
                est, _ = price(100.0, 1e9, 0.04, 0.2, 1.0, mc.normal_draws(1000, 1))
                self.assertEqual(est, 0.0)

    def test_input_errors(self):
        good = dict(S0=100.0, K=100.0, r=0.04, sigma=0.2, T=1.0)
        for price in PRICERS:
            for draws in ([], [0.5]):
                with self.subTest(price.__name__, m=len(draws)), self.assertRaises(ValueError):
                    price(**good, draws=draws)
            for name in ("S0", "K", "sigma", "T"):
                for bad in (0.0, -1.0):
                    with self.subTest(price.__name__, name=name, value=bad), self.assertRaises(ValueError):
                        price(**{**good, name: bad}, draws=[0.5, -1.0])
            price(**{**good, "r": -0.01}, draws=[0.5, -1.0])  # r is not checked

    def test_same_seed_same_result(self):
        for price in PRICERS:
            with self.subTest(price.__name__):
                self.assertEqual(price(*CASE, mc.normal_draws(1000, 7)), price(*CASE, mc.normal_draws(1000, 7)))

    def test_coverage(self):
        # Hits ~ Binomial(200, 0.95): mean 190, sd 3.1, so 184..196 is about +-2 sd.
        z = NormalDist().inv_cdf(0.975)
        for price in PRICERS:
            with self.subTest(price.__name__):
                hits = 0
                for seed in range(1, 201):
                    est, se = price(*CASE, mc.normal_draws(1000, seed))
                    hits += est - z * se <= 9.9251 <= est + z * se
                self.assertTrue(184 <= hits <= 196, hits)


class TestBlackScholes(unittest.TestCase):
    def test_running_case(self):
        # By hand: d1 = 0.3, d2 = 0.1, 100 * 0.617911 - 96.0789 * 0.539828 = 9.9251.
        self.assertAlmostEqual(mc.black_scholes_call(*CASE), 9.9251, delta=1e-4)


class TestNormalDraws(unittest.TestCase):
    def test_moments(self):
        # Tolerance = 4 standard errors of each statistic under N(0, 1): a correct
        # generator fails with probability below 1e-4.
        n = 10**5
        z = list(mc.normal_draws(n, 42))
        self.assertEqual(len(z), n)
        self.assertLess(abs(fmean(z)), 4 / math.sqrt(n))
        self.assertLess(abs(variance(z) - 1), 4 * math.sqrt(2 / n))
        share = sum(x < 1.96 for x in z) / n
        self.assertLess(abs(share - 0.975), 4 * math.sqrt(0.975 * 0.025 / n))

    def test_same_seed(self):
        self.assertEqual(list(mc.normal_draws(100, 3)), list(mc.normal_draws(100, 3)))
        self.assertNotEqual(list(mc.normal_draws(100, 3)), list(mc.normal_draws(100, 4)))

    def test_u_zero_is_redrawn(self):
        rng = mock.Mock()
        rng.random.side_effect = [0.0, 0.5]
        with mock.patch("random.Random", return_value=rng):
            self.assertEqual(list(mc.normal_draws(1, 3)), [0.0])


class TestAddedAfterRevision(unittest.TestCase):
    def test_many_equal_draws_welford(self):
        # Equal draws have variance 0. The sums version reports about 1e-8 here
        # (positive rounding residue of s2 - m C^2, so the guard cannot catch it).
        self.assertEqual(mc.price_call_mc(*CASE, [0.0] * 30)[1], 0.0)

    def test_versions_agree(self):
        draws = list(mc.normal_draws(10**4, 1))
        a, b = mc.price_call_mc_sums(*CASE, draws), mc.price_call_mc(*CASE, draws)
        self.assertAlmostEqual(a[0], b[0], delta=1e-10)
        self.assertAlmostEqual(a[1], b[1], delta=1e-10)

    def test_generator_equals_list(self):
        for price in PRICERS:
            with self.subTest(price.__name__):
                self.assertEqual(price(*CASE, mc.normal_draws(100, 5)), price(*CASE, list(mc.normal_draws(100, 5))))

    def test_grid_draws(self):
        # Quartiles of N(0, 1) from the table: -0.6745 and 0.6745; the middle of an odd grid is 0.
        lo, hi = mc.grid_draws(2)
        self.assertAlmostEqual(lo, -0.6745, delta=1e-4)
        self.assertAlmostEqual(hi, 0.6745, delta=1e-4)
        self.assertEqual(list(mc.grid_draws(5))[2], 0.0)

    def test_away_from_running_case(self):
        # The running case has T = 1 and S0 = K, which hides a missing T or a swapped S0, K.
        # Hull, Options, Futures and Other Derivatives: S0 = 42, K = 40, r = 0.1, sigma = 0.2, T = 0.5 gives 4.76.
        case = (42.0, 40.0, 0.1, 0.2, 0.5)
        self.assertAlmostEqual(mc.black_scholes_call(*case), 4.76, delta=0.005)
        for price in PRICERS:
            with self.subTest(price.__name__):
                est, se = price(*case, mc.normal_draws(10**5, 1))
                self.assertLess(abs(est - 4.76), 4 * se)  # 4 SE as for the draws; 4.76 is off by < 0.001


if __name__ == "__main__":
    unittest.main()
