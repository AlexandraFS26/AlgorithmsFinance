import math
import random
import unittest
from statistics import NormalDist
from unittest import mock

import mc

RUN = (100.0, 100.0, 0.04, 0.2, 1.0)  # S0, K, r, sigma, T
BS = 9.9251  # lecture slide 9 / lab slide 2


class PricerTests:
    # Same tests for both versions (lab s.4 step 3); subclasses set `price`.

    def test_slide_trace_five_draws(self):
        # Hand trace in notes/TRACE.md, lecture s.16: 10.0849 and 6.9217, each within 1e-4.
        est, se = self.price(*RUN, [0.5, -1.0, 1.5, 0.0, -0.5])
        self.assertLess(abs(est - 10.0849), 1e-4)
        self.assertLess(abs(se - 6.9217), 1e-4)

    def test_seven_zero_draws(self):
        # All payoffs equal e^-rT (S0 e^((r-σ²/2)T) - K) = 1.9409: variance exactly 0.
        expected = math.exp(-0.04) * (100 * math.exp(0.02) - 100)
        est, se = self.price(*RUN, [0.0] * 7)
        self.assertLess(abs(est - 1.9409), 1e-4)
        self.assertAlmostEqual(est, expected, places=12)
        self.assertEqual(se, 0.0)

    def test_strike_109_with_seven_zero_draws(self):
        # Lab s.3 "K = 109": S_T = 100 e^0.02 = 102.02 < 109, so every payoff is 0.
        est, se = self.price(100.0, 109.0, 0.04, 0.2, 1.0, [0.0] * 7)
        self.assertEqual(est, 0.0)
        self.assertEqual(se, 0.0)

    def test_huge_strike_gives_zero(self):
        est, se = self.price(100.0, 1e9, 0.04, 0.2, 1.0, mc.normal_draws(1000, 1))
        self.assertEqual(est, 0.0)
        self.assertEqual(se, 0.0)

    def test_fewer_than_two_draws_is_error(self):
        for draws in ([], [0.3]):
            with self.subTest(m=len(draws)), self.assertRaises(ValueError):
                self.price(*RUN, draws)

    def test_nonpositive_parameters_are_errors(self):
        z = [0.5, -1.0, 1.5]
        for i, name in ((0, "S0"), (1, "K"), (3, "sigma"), (4, "T")):
            for bad in (0.0, -1.0):
                args = list(RUN)
                args[i] = bad
                with self.subTest(param=name, value=bad), self.assertRaises(ValueError):
                    self.price(*args, z)

    def test_negative_rate_is_allowed(self):
        est, _ = self.price(100.0, 100.0, -0.01, 0.2, 1.0, [0.5, -1.0, 1.5])
        self.assertGreater(est, 0.0)

    def test_any_iterable_single_pass(self):
        z = [0.5, -1.0, 1.5, 0.0, -0.5]
        self.assertEqual(self.price(*RUN, iter(z)), self.price(*RUN, z))
        self.assertEqual(self.price(*RUN, (x for x in z)), self.price(*RUN, tuple(z)))

    def test_same_seed_same_result(self):
        a = self.price(*RUN, mc.normal_draws(2000, 42))
        b = self.price(*RUN, mc.normal_draws(2000, 42))
        self.assertEqual(a, b)

    def test_coverage_200_seeds(self):
        # 95% interval est ± 1.96 SE, m = 1,000, seeds 1..200: lab s.3 expects 184..196.
        hits = 0
        for seed in range(1, 201):
            est, se = self.price(*RUN, mc.normal_draws(1000, seed))
            hits += abs(est - BS) <= 1.96 * se
        self.assertGreaterEqual(hits, 184)
        self.assertLessEqual(hits, 196)


class TestSums(PricerTests, unittest.TestCase):
    price = staticmethod(mc.price_call_mc_sums)


class TestWelford(PricerTests, unittest.TestCase):
    price = staticmethod(mc.price_call_mc_welford)

    def test_default_pricer_is_welford(self):
        self.assertIs(mc.price_call_mc, mc.price_call_mc_welford)


class TestBlackScholes(unittest.TestCase):
    def test_running_case(self):
        # Lecture s.9: 9.9251 (4 d.p.), i.e. |diff| < 5e-5.
        self.assertLess(abs(mc.black_scholes_call(*RUN) - BS), 5e-5)


class TestNormalDraws(unittest.TestCase):
    N = 100_000

    @classmethod
    def setUpClass(cls):
        cls.z = list(mc.normal_draws(cls.N, 2026))

    def test_count(self):
        self.assertEqual(len(self.z), self.N)
        self.assertEqual(list(mc.normal_draws(0, 1)), [])

    def test_mean(self):
        # SE of the mean = 1/sqrt(1e5) = 0.0032; tolerance 5 SE = 0.016.
        self.assertLess(abs(sum(self.z) / self.N), 0.016)

    def test_variance(self):
        # SD of the sample variance ≈ sqrt(2/n) = 0.0045; tolerance 5 SD = 0.023.
        mean = sum(self.z) / self.N
        var = sum((x - mean) ** 2 for x in self.z) / (self.N - 1)
        self.assertLess(abs(var - 1.0), 0.023)

    def test_share_below_1_96(self):
        # Binomial SD = sqrt(0.975 * 0.025 / 1e5) = 0.00049; tolerance 5 SD = 0.0025.
        share = sum(x < 1.96 for x in self.z) / self.N
        self.assertLess(abs(share - 0.975), 0.0025)

    def test_same_seed_same_draws(self):
        self.assertEqual(list(mc.normal_draws(500, 7)), list(mc.normal_draws(500, 7)))
        self.assertNotEqual(list(mc.normal_draws(500, 7)), list(mc.normal_draws(500, 8)))

    def test_inversion_of_seeded_uniforms(self):
        rng = random.Random(5)
        expected = [NormalDist().inv_cdf(rng.random()) for _ in range(10)]
        self.assertEqual(list(mc.normal_draws(10, 5)), expected)

    def test_u_zero_is_redrawn(self):
        fake = mock.Mock()
        fake.random.side_effect = [0.0, 0.5, 0.0, 0.0, 0.975]
        with mock.patch("mc.random.Random", return_value=fake):
            z = list(mc.normal_draws(2, 3))
        self.assertEqual(z, [0.0, NormalDist().inv_cdf(0.975)])


class TestGridDraws(unittest.TestCase):
    def test_values(self):
        inv = NormalDist().inv_cdf
        self.assertEqual(list(mc.grid_draws(4)), [inv(0.125), inv(0.375), inv(0.625), inv(0.875)])

    def test_symmetric_and_count(self):
        z = list(mc.grid_draws(1001))
        self.assertEqual(len(z), 1001)
        self.assertEqual(z[500], 0.0)
        for a, b in zip(z, reversed(z)):
            self.assertAlmostEqual(a, -b, places=12)


if __name__ == "__main__":
    unittest.main()
