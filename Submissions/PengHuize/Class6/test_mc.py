import unittest
from math import exp, sqrt
from statistics import stdev

from mc import normal_draws, grid_draws, black_scholes_call, price_call_mc_sums, price_call_mc_welford

CASE = dict(S0=100.0, K=100.0, r=0.04, sigma=0.2, T=1.0)
BS = 9.9251  # from the slides
PRICERS = [price_call_mc_sums, price_call_mc_welford]


class TestPricer(unittest.TestCase):
    def test_black_scholes(self):
        self.assertAlmostEqual(black_scholes_call(**CASE), BS, delta=1e-4)

    def test_five_draw_trace(self):
        for f in PRICERS:
            c, se = f(**CASE, draws=[0.5, -1, 1.5, 0, -0.5])
            self.assertAlmostEqual(c, 10.0849, delta=1e-4)
            self.assertAlmostEqual(se, 6.9217, delta=1e-4)

    def test_seven_zero_draws(self):
        # every payoff equals e^{-rT}(S0 e^{(r - sigma^2/2)T} - K) = 1.9409
        for f in PRICERS:
            c, se = f(**CASE, draws=[0.0] * 7)
            self.assertAlmostEqual(c, 1.9409, delta=1e-4)
            self.assertEqual(se, 0.0)

    def test_deep_out_of_the_money(self):
        for f in PRICERS:
            c, se = f(**{**CASE, "K": 1e9}, draws=normal_draws(1000, 1))
            self.assertEqual((c, se), (0.0, 0.0))

    def test_bad_inputs(self):
        for f in PRICERS:
            for bad in ({"S0": 0}, {"K": -1}, {"sigma": 0}, {"T": 0}):
                with self.assertRaises(ValueError):
                    f(**{**CASE, **bad}, draws=[0.1, 0.2])
            for draws in ([], [0.3]):
                with self.assertRaises(ValueError):
                    f(**CASE, draws=draws)

    def test_same_seed_same_result(self):
        for f in PRICERS:
            a = f(**CASE, draws=normal_draws(1000, 7))
            b = f(**CASE, draws=normal_draws(1000, 7))
            self.assertEqual(a, b)

    def test_coverage(self):
        # 200 intervals, each covers with p = 0.95: count ~ Binomial(200, 0.95),
        # mean 190, sd ~3.1, so 184..196 is roughly +-2 sd.
        for f in PRICERS:
            hits = 0
            for seed in range(1, 201):
                c, se = f(**CASE, draws=normal_draws(1000, seed))
                hits += abs(c - BS) <= 1.96 * se
            self.assertTrue(184 <= hits <= 196, hits)

    def small_variance(self, f):
        # payoffs ~95 that differ only by ~1e-5: s2 and m*c^2 nearly cancel.
        # Reference: statistics.stdev on the payoffs, computed independently.
        p = {**CASE, "K": 1.0, "sigma": 1e-7}
        z = list(normal_draws(1000, 3))
        ys = [exp(-0.04) * (100 * exp(0.04 - 1e-14 / 2 + 1e-7 * x) - 1) for x in z]
        ref = stdev(ys) / sqrt(len(ys))
        self.assertAlmostEqual(f(**p, draws=z)[1] / ref, 1.0, delta=1e-6)

    def test_small_variance_welford(self):
        self.small_variance(price_call_mc_welford)

    @unittest.expectedFailure  # kept to document why we revised: sums is off by ~3%
    def test_small_variance_sums(self):
        self.small_variance(price_call_mc_sums)


class TestNormalDraws(unittest.TestCase):
    # n = 1e5; each tolerance is about 4 standard errors of the statistic
    def setUp(self):
        self.z = list(normal_draws(10**5, 123))
        self.n = len(self.z)

    def test_grid(self):
        # quartiles of N(0,1) from a normal table: +-0.6745
        a, b = grid_draws(2)
        self.assertAlmostEqual(a, -0.6745, delta=1e-4)
        self.assertAlmostEqual(b, 0.6745, delta=1e-4)

    def test_count(self):
        self.assertEqual(self.n, 10**5)

    def test_mean(self):
        # se of the mean = 1/sqrt(n) = 0.0032
        self.assertAlmostEqual(sum(self.z) / self.n, 0.0, delta=0.013)

    def test_variance(self):
        # se of the sample variance of a normal = sqrt(2/n) = 0.0045
        mean = sum(self.z) / self.n
        var = sum((x - mean) ** 2 for x in self.z) / (self.n - 1)
        self.assertAlmostEqual(var, 1.0, delta=0.018)

    def test_share_below_1_96(self):
        # se of a proportion = sqrt(0.975 * 0.025 / n) = 0.0005
        share = sum(x < 1.96 for x in self.z) / self.n
        self.assertAlmostEqual(share, 0.975, delta=0.002)


if __name__ == "__main__":
    unittest.main()
