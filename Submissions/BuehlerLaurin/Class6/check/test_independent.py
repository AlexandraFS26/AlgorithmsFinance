"""Blind independent tests: stdlib unittest, also discoverable by pytest."""

import math
from pathlib import Path
import random
import runpy
from statistics import NormalDist
import unittest
from unittest.mock import patch

import mc

# Resolve the sibling oracle under either unittest or pytest import modes.
reference_price = runpy.run_path(str(Path(__file__).with_name('reference.py')))['price']
CASE = (100.0, 100.0, 0.04, 0.2, 1.0)
VERSIONS = ('price_call_mc_sums', 'price_call_mc_welford')


class OnePass:
    def __init__(self, values):
        self.values = values
        self.iterations = 0
        self.yielded = 0

    def __iter__(self):
        self.iterations += 1
        if self.iterations != 1:
            raise AssertionError('draw iterable consumed more than once')
        for value in self.values:
            self.yielded += 1
            yield value


class IndependentTests(unittest.TestCase):
    def assert_pair_close(self, actual, expected, relative=1e-12):
        self.assertIsInstance(actual, tuple)
        self.assertEqual(len(actual), 2)
        for got, want in zip(actual, expected):
            self.assertTrue(math.isfinite(got))
            self.assertAlmostEqual(got, want, delta=relative * max(1.0, abs(want)))

    def test_R1_inversion_length_and_seed(self):
        for m in (0, 1, 23):
            rng = random.Random(731)
            expected = [NormalDist().inv_cdf(rng.random()) for _ in range(m)]
            actual = list(mc.normal_draws(m, 731))
            self.assertEqual(len(actual), m)
            for got, want in zip(actual, expected):
                self.assertAlmostEqual(got, want, delta=1e-12 * max(1, abs(want)))
            self.assertEqual(actual, list(mc.normal_draws(m, 731)))

    def test_R1_zero_uniform_is_redrawn(self):
        # Patch the class method: works for random.Random and imported aliases.
        with patch.object(random.Random, 'random',
                          side_effect=(0.0, 0.5, 0.0, 0.0, 0.75)) as uniform:
            actual = list(mc.normal_draws(2, 731))
        self.assertEqual(len(actual), 2)
        self.assertAlmostEqual(actual[0], 0.0, delta=1e-12)
        self.assertAlmostEqual(actual[1], NormalDist().inv_cdf(0.75), delta=1e-12)
        self.assertEqual(uniform.call_count, 5)

    def test_R2_invalid_counts_and_parameters(self):
        for name in VERSIONS:
            fn = getattr(mc, name)
            for draws in ([], [0.0], iter(()), iter((0.0,))):
                with self.subTest(version=name, draws=repr(draws)):
                    with self.assertRaises(ValueError):
                        fn(*CASE, draws)
            for index in (0, 1, 3, 4):
                for bad in (0.0, -1.0):
                    args = list(CASE)
                    args[index] = bad
                    with self.subTest(version=name, parameter=index, value=bad):
                        with self.assertRaises(ValueError):
                            fn(*args, iter((0.0, 1.0)))

    def test_R2_iterables_oracle_and_rates(self):
        rng = random.Random(819)
        seeded = [NormalDist().inv_cdf(rng.random()) for _ in range(31)]
        for name in VERSIONS:
            for rate in (-0.07, 0.0, 0.04):
                args = (87.0, 93.0, rate, 0.31, 1.7)
                for values in ((-1.0, 2.0), seeded):
                    expected = reference_price(*args, values)
                    for kind in ('list', 'tuple', 'generator', 'one_pass'):
                        draws = {'list': lambda: list(values), 'tuple': lambda: tuple(values),
                                 'generator': lambda: (x for x in values),
                                 'one_pass': lambda: OnePass(values)}[kind]()
                        with self.subTest(version=name, rate=rate, m=len(values), kind=kind):
                            self.assert_pair_close(getattr(mc, name)(*args, draws), expected, 1e-9)
                            if kind == 'one_pass':
                                self.assertEqual(draws.iterations, 1)
                                self.assertEqual(draws.yielded, len(values))

    def test_R3_black_scholes(self):
        self.assertAlmostEqual(mc.black_scholes_call(*CASE), 9.9251, delta=1e-4)
        for args in (CASE, (81.0, 92.0, -0.02, 0.37, 2.3)):
            spot, strike, rate, vol, maturity = args
            d1 = (math.log(spot / strike) + (rate + vol**2 / 2) * maturity) / (vol * math.sqrt(maturity))
            d2 = d1 - vol * math.sqrt(maturity)
            cdf = lambda x: 0.5 * math.erfc(-x / math.sqrt(2))
            expected = spot * cdf(d1) - strike * math.exp(-rate * maturity) * cdf(d2)
            with self.subTest(args=args):
                self.assertAlmostEqual(mc.black_scholes_call(*args), expected,
                                       delta=1e-12 * max(1, abs(expected)))

    def test_R4_worked_example(self):
        draws = (0.5, -1.0, 1.5, 0.0, -0.5)
        expected = reference_price(*CASE, draws)
        self.assertAlmostEqual(expected[0], 10.0849, delta=1e-4)
        self.assertAlmostEqual(expected[1], 6.9217, delta=1e-4)
        for name in VERSIONS:
            with self.subTest(version=name):
                actual = getattr(mc, name)(*CASE, iter(draws))
                self.assertAlmostEqual(actual[0], 10.0849, delta=1e-4)
                self.assertAlmostEqual(actual[1], 6.9217, delta=1e-4)
                self.assert_pair_close(actual, expected)

    def test_R4_seven_zero_draws(self):
        expected = math.exp(-0.04) * (100 * math.exp(0.02) - 100)
        for name in VERSIONS:
            with self.subTest(version=name):
                estimate, se = getattr(mc, name)(*CASE, (0.0 for _ in range(7)))
                self.assertAlmostEqual(estimate, 1.9409, delta=1e-4)
                self.assertAlmostEqual(estimate, expected, delta=1e-12 * expected)
                self.assertEqual(se, 0.0)

    def test_R4_strike_109_seven_zero_draws(self):
        for name in VERSIONS:
            with self.subTest(version=name):
                self.assertEqual(getattr(mc, name)(100, 109, .04, .2, 1,
                                                  (0.0 for _ in range(7))), (0.0, 0.0))

    def test_R4_extra_strike_one_billion(self):
        for name in VERSIONS:
            with self.subTest(version=name):
                self.assertEqual(getattr(mc, name)(100, 1e9, .04, .2, 1,
                                                  iter((.5, -1, 1.5, 0, -.5))), (0.0, 0.0))

    def test_R4_same_seed_same_price(self):
        for name in VERSIONS:
            with self.subTest(version=name):
                fn = getattr(mc, name)
                self.assertEqual(fn(*CASE, mc.normal_draws(1000, 42)),
                                 fn(*CASE, mc.normal_draws(1000, 42)))

    def test_R4_normal_statistics(self):
        draws = list(mc.normal_draws(100_000, 42))
        self.assertEqual(len(draws), 100_000)
        mean = math.fsum(draws) / len(draws)
        variance = math.fsum((z - mean)**2 for z in draws) / (len(draws) - 1)
        share = sum(z < 1.96 for z in draws) / len(draws)
        # About 5 SE: mean 1/sqrt(n)=.00316; variance sqrt(2/(n-1))=.00447;
        # share sqrt(.975*.025/n)=.000494. Fixed seed avoids run-to-run flakiness.
        self.assertAlmostEqual(mean, 0, delta=.016)
        self.assertAlmostEqual(variance, 1, delta=.023)
        self.assertAlmostEqual(share, .975, delta=.0025)

    def test_R4_coverage(self):
        # The task prescribes 184..196, rather than exactly the mean 190.
        # Binomial(200,.95) has SD sqrt(200*.95*.05)=3.08; use its stated range.
        for name in VERSIONS:
            covered = 0
            for seed in range(1, 201):
                estimate, se = getattr(mc, name)(*CASE, mc.normal_draws(1000, seed))
                self.assertTrue(math.isfinite(estimate) and math.isfinite(se) and se >= 0)
                covered += estimate - 1.96 * se <= 9.9251 <= estimate + 1.96 * se
            with self.subTest(version=name):
                self.assertGreaterEqual(covered, 184)
                self.assertLessEqual(covered, 196)

    def test_R5_default_alias(self):
        self.assertIs(mc.price_call_mc, mc.price_call_mc_welford)

    def test_R6_grid_values(self):
        for m in (1, 2, 7, 10, 100, 1000, 10_000, 100_000):
            actual = list(mc.grid_draws(m))
            self.assertEqual(len(actual), m)
            for i, got in enumerate(actual, 1):
                want = NormalDist().inv_cdf((i - .5) / m)
                if not math.isclose(got, want, rel_tol=1e-12, abs_tol=1e-12):
                    self.fail(f'grid m={m}, i={i}: {got!r} != {want!r}')


if __name__ == '__main__':
    unittest.main()
