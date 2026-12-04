import unittest
from pricer import (normal_draws, black_scholes_call,
                    price_call_mc_sums, price_call_mc_welford)

CASE = (100.0, 100.0, 0.04, 0.20, 1.0)   # S0, K, r, sigma, T
BS = 9.9251
PRICERS = (price_call_mc_sums, price_call_mc_welford)

class TestBlackScholes(unittest.TestCase):
    def test_known_value(self):
        self.assertAlmostEqual(black_scholes_call(*CASE), BS, delta=1e-4)

class TestPricer(unittest.TestCase):
    def test_slide_trace(self):
        for price in PRICERS:
            est, se = price(*CASE, [0.5, -1, 1.5, 0, -0.5])
            self.assertAlmostEqual(est, 10.0849, delta=1e-4)
            self.assertAlmostEqual(se, 6.9217, delta=1e-4)

    def test_seven_zero_draws(self):
        for price in PRICERS:
            est, se = price(*CASE, [0.0] * 7)
            self.assertAlmostEqual(est, 1.9409, delta=1e-4)
            self.assertEqual(se, 0.0)

    def test_deep_out_of_the_money(self):
        for price in PRICERS:
            est, _ = price(100, 1e9, 0.04, 0.2, 1, normal_draws(1000, 1))
            self.assertEqual(est, 0.0)

    def test_invalid_inputs(self):
        for price in PRICERS:
            with self.assertRaises(ValueError):
                price(*CASE, [0.3])                        # m < 2
            with self.assertRaises(ValueError):
                price(100, 100, 0.04, 0.0, 1, [0.1, 0.2])  # sigma = 0

    def test_same_seed_same_result(self):
        for price in PRICERS:
            a = price(*CASE, normal_draws(1000, 7))
            b = price(*CASE, normal_draws(1000, 7))
            self.assertEqual(a, b)

    def test_coverage(self):
        for price in PRICERS:
            hits = 0
            for seed in range(1, 201):
                est, se = price(*CASE, normal_draws(1000, seed))
                if abs(est - BS) <= 1.96 * se:
                    hits += 1
            self.assertTrue(184 <= hits <= 196, hits)

class TestNormalDraws(unittest.TestCase):
    def test_moments(self):
        n = 10**5
        z = list(normal_draws(n, 42))
        mean = sum(z) / n
        var = sum((x - mean) ** 2 for x in z) / (n - 1)
        share = sum(x < 1.96 for x in z) / n
        # tolerances about 5 standard errors:
        self.assertAlmostEqual(mean, 0.0, delta=0.015)      # se = 1/sqrt(n) ~ 0.0032
        self.assertAlmostEqual(var, 1.0, delta=0.02)        # se = sqrt(2/n) ~ 0.0045
        self.assertAlmostEqual(share, 0.975, delta=0.0025)  # se ~ 0.0005

if __name__ == "__main__":
    unittest.main()