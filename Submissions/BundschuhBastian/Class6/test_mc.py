import unittest
from math import exp, sqrt
from statistics import NormalDist

from mc import (black_scholes_call, grid_draws, normal_draws,
                price_call_mc_sums, price_call_mc_welford)

P = dict(S0=100, K=100, r=0.04, sigma=0.2, T=1)  # slide parameters
PRICERS = (price_call_mc_sums, price_call_mc_welford)
BS = black_scholes_call(**P)


class TestMC(unittest.TestCase):
    def test_black_scholes(self):
        self.assertAlmostEqual(BS, 9.9251, places=4)

    def test_five_draw_trace(self):
        for f in PRICERS:
            est, se = f(**P, draws=[0.5, -1, 1.5, 0, -0.5])
            self.assertAlmostEqual(est, 10.0849, places=4)
            self.assertAlmostEqual(se, 6.9217, places=4)

    def test_seven_zeros(self):
        for f in PRICERS:
            est, se = f(**P, draws=[0] * 7)
            self.assertAlmostEqual(est, 1.9409, places=4)
            self.assertAlmostEqual(est, exp(-0.04) * (100 * exp(0.04 - 0.02) - 100), places=12)
            self.assertEqual(se, 0)

    def test_deep_out_of_the_money(self):
        for f in PRICERS:
            self.assertEqual(f(**{**P, "K": 1e9}, draws=normal_draws(1000, 1)), (0, 0))

    def test_errors(self):
        for f in PRICERS:
            for bad in ([], [0.0]):  # m < 2
                with self.assertRaises(ValueError):
                    f(**P, draws=bad)
            for name in ("S0", "K", "sigma", "T"):  # includes sigma = 0
                for v in (0, -1):
                    with self.assertRaises(ValueError):
                        f(**{**P, name: v}, draws=[0.0, 1.0])

    def test_same_seed_same_result(self):
        for f in PRICERS:
            self.assertEqual(f(**P, draws=normal_draws(1000, 7)), f(**P, draws=normal_draws(1000, 7)))

    def test_normal_draws_distribution(self):
        m = 10**5
        z = list(normal_draws(m, 1))
        mean = sum(z) / m
        var = sum((x - mean) ** 2 for x in z) / (m - 1)
        p = NormalDist().cdf(1.96)
        share = sum(x < 1.96 for x in z) / m
        # tolerance = 4 standard errors of each sample statistic under N(0,1)
        self.assertLess(abs(mean), 4 / sqrt(m))                 # SE of mean = 1/sqrt(m)
        self.assertLess(abs(var - 1), 4 * sqrt(2 / m))          # SE of variance = sqrt(2/m)
        self.assertLess(abs(share - p), 4 * sqrt(p * (1 - p) / m))

    def test_coverage(self):
        for f in PRICERS:
            hits = 0
            for seed in range(1, 201):
                est, se = f(**P, draws=normal_draws(1000, seed))
                hits += abs(est - 9.9251) <= 1.96 * se
            self.assertTrue(184 <= hits <= 196, hits)


class TestAddedAfterRevision(unittest.TestCase):
    def test_cancellation_30_equal_draws(self):
        # this case is why Welford replaced the sums
        self.assertEqual(price_call_mc_welford(**P, draws=[0.0] * 30)[1], 0)
        se = price_call_mc_sums(**P, draws=[0.0] * 30)[1]
        self.assertTrue(0 < se < 1e-6, se)

    def test_versions_agree(self):
        z = list(normal_draws(10_000, 42))
        for a, b in zip(price_call_mc_sums(**P, draws=z), price_call_mc_welford(**P, draws=z)):
            self.assertAlmostEqual(a, b, delta=1e-9)

    def test_grid_draws(self):
        g = list(grid_draws(4))
        self.assertEqual(len(g), 4)
        self.assertEqual(g, sorted(g))
        self.assertEqual(g[0], -g[-1])
        self.assertAlmostEqual(sum(g), 0, delta=1e-12)


if __name__ == "__main__":
    unittest.main()
