import math
import random
import statistics
import unittest
from unittest import mock

import mc

P = (100, 100, 0.04, 0.2, 1)
BOTH = (mc.price_call_mc_sums, mc.price_call_mc)
NAN = float("nan")


class Untouchable:
    def __iter__(self):
        raise AssertionError("draws read before the parameters were checked")


class Pricers(unittest.TestCase):
    def test_black_scholes(self):
        self.assertAlmostEqual(mc.black_scholes_call(*P), 9.9251, delta=1e-4)
        self.assertAlmostEqual(mc.black_scholes_call(42, 40, 0.1, 0.2, 0.5), 4.76, delta=5e-3)   # Hull, ch. 15

    def test_shared(self):
        for f in BOTH:
            with self.subTest(f.__name__):
                est, se = f(*P, (0.5, -1, 1.5, 0, -0.5))            # trace in the Class 6 slides
                self.assertAlmostEqual(est, 10.0849, delta=1e-4)
                self.assertAlmostEqual(se, 6.9217, delta=1e-4)
                for zeros in ([0] * 7, [0.0] * 7):
                    est, se = f(*P, zeros)
                    self.assertAlmostEqual(est, 1.9409, delta=1e-4)
                    self.assertEqual(se, 0.0)
                self.assertEqual(f(100, 1e9, 0.04, 0.2, 1, mc.normal_draws(1000, 1)), (0.0, 0.0))
                at_break_even = [0.14507049156950458] * 5            # one ulp above the break-even draw
                self.assertGreaterEqual(f(100, 105, 0.03, 0.25, 2, at_break_even)[0], 0.0)
                z = list(mc.normal_draws(500, 3))
                self.assertEqual(f(*P, z), f(*P, iter(z)))           # generator or list
                self.assertEqual(f(*P, mc.normal_draws(500, 3)), f(*P, z))        # same seed
                self.assertNotEqual(f(*P, mc.normal_draws(500, 2)), f(*P, z))
                prices = [f(100, K, 0.04, 0.2, 1, z)[0] for K in (50, 90, 100, 110, 200)]
                self.assertEqual(prices, sorted(prices, reverse=True))

    def test_errors(self):
        for f in BOTH:
            with self.subTest(f.__name__):
                for draws in ([0.3], []):
                    self.assertRaises(ValueError, f, *P, draws)
                for i in (0, 1, 3, 4):                               # S0, K, sigma, T
                    for bad in (0, -1, NAN):
                        args = list(P)
                        args[i] = bad
                        self.assertRaises(ValueError, f, *args, [0.1, 0.2])
                self.assertRaises(ValueError, f, 100, 100, 0.04, 0, 1, Untouchable())
                self.assertTrue(all(math.isnan(x) for x in f(*P, [0.1, NAN, 0.3])))   # not a zero payoff
                self.assertTrue(math.isnan(f(100, 1e9, 0.04, 0.2, 1, [0.1, NAN])[0]))  # nor when nothing pays
                self.assertEqual(f(100, 100, 0, 40, 1, [0.1, 0.2]), (0.0, 0.0))       # a underflows to 0

    def test_oracle(self):
        rng = random.Random(6)
        for _ in range(300):
            S0, K = rng.uniform(1, 200), rng.uniform(1, 200)
            r, sigma, T = rng.uniform(-0.05, 0.1), rng.uniform(0.05, 0.8), rng.uniform(0.1, 3)
            z = [rng.gauss(0, 1) for _ in range(rng.randint(2, 400))]
            ys = [max(S0 * math.exp((r - sigma**2 / 2) * T + sigma * math.sqrt(T) * x) - K, 0) for x in z]
            d = math.exp(-r * T)
            want = d * math.fsum(ys) / len(ys), d * statistics.stdev(ys) / math.sqrt(len(ys))
            for f in BOTH:
                for got, ref in zip(f(S0, K, r, sigma, T, z), want):
                    self.assertTrue(math.isclose(got, ref, rel_tol=1e-9, abs_tol=1e-12), (f.__name__, got, ref))

    def test_coverage(self):
        # 200 intervals at 95%: 190 +- 2 * sqrt(200 * 0.95 * 0.05) = 190 +- 6
        hits = {f: 0 for f in BOTH}
        for seed in range(1, 201):
            z = list(mc.normal_draws(1000, seed))
            for f in BOTH:
                est, se = f(*P, z)
                hits[f] += abs(est - 9.9251) <= 1.96 * se
        for f in BOTH:
            self.assertTrue(184 <= hits[f] <= 196, hits[f])


class NewCases(unittest.TestCase):          # added with the revision; the sums version fails the first two
    def test_constant_draws(self):
        rng = random.Random(1)
        for _ in range(200):
            draws = [rng.uniform(-2, 2)] * rng.randint(2, 50)
            self.assertEqual(mc.price_call_mc(rng.uniform(1, 1e6), 100, 0.04, 0.2, 1, draws)[1], 0.0)

    def test_small_variance(self):
        z = list(mc.normal_draws(1000, 7))
        ref = 1e6 * 1e-7 * statistics.stdev(z) / math.sqrt(1000)     # payoff is linear in z to 1e-7
        self.assertAlmostEqual(mc.price_call_mc(1e6, 1, 0, 1e-7, 1, z)[1], ref, delta=1e-8)

    def test_scale(self):
        z = list(mc.normal_draws(1000, 5))
        est, se = mc.price_call_mc(*P, z)
        for c in (1e-100, 1e-6, 1e6, 1e100):
            got = mc.price_call_mc(100 * c, 100 * c, 0.04, 0.2, 1, z)
            self.assertTrue(math.isclose(got[0], est * c, rel_tol=1e-12))
            self.assertTrue(math.isclose(got[1], se * c, rel_tol=1e-12))

    def test_many_blocks(self):             # 20,000 draws span five blocks; version 1 is the reference
        z = list(mc.normal_draws(20000, 8))
        for K in (60, 100, 150):
            pair = zip(mc.price_call_mc(100, K, 0.04, 0.2, 1, iter(z)), mc.price_call_mc_sums(100, K, 0.04, 0.2, 1, z))
            self.assertTrue(all(math.isclose(g, w, rel_tol=1e-9) for g, w in pair))


class Draws(unittest.TestCase):
    def test_moments(self):
        # tolerances are about four standard deviations of each statistic at m = 1e5:
        # mean 1/sqrt(m) = 0.0032, variance sqrt(2/m) = 0.0045, share sqrt(0.975 * 0.025 / m) = 0.0005
        z = list(mc.normal_draws(10**5, 42))
        self.assertAlmostEqual(statistics.fmean(z), 0, delta=0.013)
        self.assertAlmostEqual(statistics.variance(z), 1, delta=0.018)
        self.assertAlmostEqual(sum(x < 1.96 for x in z) / len(z), 0.975, delta=0.002)

    def test_sequence(self):
        rnd = random.Random(42)
        self.assertEqual(list(mc.normal_draws(50, 42)), [statistics.NormalDist().inv_cdf(rnd.random()) for _ in range(50)])

    def test_redraw_on_zero(self):
        with mock.patch("random.Random") as fake:
            fake.return_value.random.side_effect = [0.0, 0.0, 0.5]
            self.assertEqual(list(mc.normal_draws(1, 9)), [0.0])

    def test_grid(self):
        g = list(mc.grid_draws(4))
        self.assertAlmostEqual(g[0], -1.1503, delta=1e-4)            # inv_cdf(0.125)
        self.assertEqual(g, sorted(g))
        for lo, hi in zip(g, reversed(g)):
            self.assertAlmostEqual(lo, -hi, delta=1e-12)
        self.assertEqual(list(mc.grid_draws(0)), [])
        self.assertEqual(list(mc.normal_draws(0, 1)), [])

