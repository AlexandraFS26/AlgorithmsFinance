"""Tests for mc.py; expected values derived by hand in 00_docs/SPEC.md. Run: python -m unittest test_mc -v"""
import math
import unittest

import mc

CASE = (100.0, 100.0, 0.04, 0.2, 1.0)  # S0, K, r, sigma, T
BS = 9.9251
FIVE = (0.5, -1.0, 1.5, 0.0, -0.5)


class DrawTests(unittest.TestCase):
    def test_black_scholes(self):
        self.assertAlmostEqual(mc.black_scholes_call(*CASE), BS, delta=1e-4)

    def test_normal_draws_moments(self):
        m = 10**5
        z = list(mc.normal_draws(m, 42))
        self.assertEqual(len(z), m)
        mean = sum(z) / m
        var = sum((x - mean) ** 2 for x in z) / (m - 1)
        share = sum(x < 1.96 for x in z) / m
        # Each tolerance is 4 standard errors of the statistic for N(0,1) draws:
        # sd(mean) = 1/sqrt(m) = 0.00316; sd(sample variance) = sqrt(2/m) = 0.00447;
        # sd(share) = sqrt(p(1-p)/m) = 0.000494 with p = Phi(1.96) = 0.975.
        self.assertAlmostEqual(mean, 0.0, delta=4 / math.sqrt(m))
        self.assertAlmostEqual(var, 1.0, delta=4 * math.sqrt(2 / m))
        self.assertAlmostEqual(share, 0.975, delta=4 * math.sqrt(0.975 * 0.025 / m))

    def test_normal_draws_seeded(self):
        self.assertEqual(list(mc.normal_draws(100, 7)), list(mc.normal_draws(100, 7)))
        self.assertNotEqual(list(mc.normal_draws(100, 7)), list(mc.normal_draws(100, 8)))

    def test_grid_draws_two(self):
        # Midpoints u = 1/4, 3/4: Phi^-1(3/4) = 0.6744897501960817 (the upper quartile), symmetric.
        for got, want in zip(mc.grid_draws(2), (-0.6744897501960817, 0.6744897501960817), strict=True):
            self.assertAlmostEqual(got, want, delta=1e-12)

    def test_slide_name(self):
        self.assertIs(mc.price_call_mc, mc.price_call_mc_welford)


class PricerTests:
    """Same tests for both pricer versions; subclasses set `name`."""

    def price(self, *args):
        return getattr(mc, self.name)(*args)

    def test_five_draw_trace(self):
        est, se = self.price(*CASE, FIVE)
        self.assertAlmostEqual(est, 10.0849, delta=1e-4)
        self.assertAlmostEqual(se, 6.9217, delta=1e-4)

    def test_seven_zero_draws(self):
        est, se = self.price(*CASE, [0.0] * 7)
        exact = math.exp(-0.04) * (100.0 * math.exp(0.02) - 100.0)  # e^(-rT)(S0 e^((r-sigma^2/2)T) - K)
        self.assertAlmostEqual(exact, 1.9409, delta=1e-4)
        self.assertAlmostEqual(est, exact, delta=1e-12)
        # True SE is 0. In the sums version s2 - m*C^2 rounds to about -4e-15 here; it must be
        # clamped to 0, not give a tiny SE, a NaN or a math domain error.
        self.assertGreaterEqual(se, 0.0)
        self.assertLessEqual(se, 1e-12)

    def test_deep_out_of_the_money(self):
        self.assertEqual(self.price(100.0, 1e9, 0.04, 0.2, 1.0, FIVE), (0.0, 0.0))

    def test_payoff_never_negative(self):
        # z sits just above zstar = (ln K - mu)/vol after rounding, where exp(mu + vol*z) - K
        # rounds below 0: the payoff must still be clamped at 0.
        est, _ = self.price(100.0, 19.0, 0.04, 0.2, 1.0, [-8.403656034108254] * 2)
        self.assertGreaterEqual(est, 0.0)

    def test_input_errors(self):
        bad = [
            (CASE, [0.5]),  # one draw
            (CASE, []),  # no draws
            ((100.0, 100.0, 0.04, 0.0, 1.0), FIVE),  # sigma = 0
            ((100.0, 100.0, 0.04, -0.2, 1.0), FIVE),
            ((0.0, 100.0, 0.04, 0.2, 1.0), FIVE),
            ((-100.0, 100.0, 0.04, 0.2, 1.0), FIVE),
            ((100.0, 0.0, 0.04, 0.2, 1.0), FIVE),
            ((100.0, 100.0, 0.04, 0.2, 0.0), FIVE),
        ]
        for params, draws in bad:
            with self.subTest(params=params, m=len(draws)), self.assertRaises(ValueError):
                self.price(*params, draws)

    def test_same_seed_same_result(self):
        self.assertEqual(self.price(*CASE, mc.normal_draws(1000, 3)), self.price(*CASE, mc.normal_draws(1000, 3)))

    def test_coverage(self):
        # 200 independent 95% intervals: count ~ Binomial(200, 0.95), mean 190, sd 3.08.
        hits = 0
        for seed in range(1, 201):
            est, se = self.price(*CASE, mc.normal_draws(1000, seed))
            hits += abs(est - BS) <= 1.96 * se
        self.assertTrue(184 <= hits <= 196, hits)


class SumsTests(PricerTests, unittest.TestCase):
    name = "price_call_mc_sums"


class WelfordTests(PricerTests, unittest.TestCase):
    name = "price_call_mc_welford"


if __name__ == "__main__":
    unittest.main()
