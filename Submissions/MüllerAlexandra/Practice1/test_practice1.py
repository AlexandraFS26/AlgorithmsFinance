"""Tests written before the estimators. Expected values by hand from the task table.

Run: py -m unittest -v test_practice1
"""

import math
import unittest

from practice1 import (DUPLICATE_VALUES, duplicate_losses, estimate_var_es_v1,
                       estimate_var_es_v2, synthetic_losses)

VERSIONS = (estimate_var_es_v1, estimate_var_es_v2)   # every estimator test runs on both
TOL = 1e-12
CASE = [-12.0, 35.0, 8.0, -40.0, 61.0, 3.1, -3.0, 5.2, 91.0, -18.0]   # slide running case

# (name, losses, alpha, expected (VaR, ES)); calculations in the task table.
NUMERIC = [
    # sorted [-40,-18,-12,-3,3.1,5.2,8,35,61,91]; k = ceil(8.0) = 8; VaR 35; ES (61+91)/2
    ("running case", CASE, 0.8, (35.0, 76.0)),
    # sorted [1,2,4,5]; k = 2; VaR 2; ES (4+5)/2
    ("four losses", [1.0, 5.0, 2.0, 4.0], 0.5, (2.0, 4.5)),
    # sorted [-1,2,2,2,10]; k = 3; VaR 2; ES (2+10)/2 -- A[k] excluded although A[4] = 2
    ("duplicate-heavy tail", [-1.0, 2.0, 2.0, 2.0, 10.0], 0.6, (2.0, 6.0)),
    # k = 3; VaR 7; ES 7/1
    ("all equal", [7.0, 7.0, 7.0, 7.0], 0.75, (7.0, 7.0)),
]


class TestEstimators(unittest.TestCase):
    def test_numeric_cases(self):
        for f in VERSIONS:
            for name, losses, alpha, (var, es) in NUMERIC:
                with self.subTest(f.__name__, case=name):
                    got_var, got_es = f(list(losses), alpha, 42)
                    self.assertAlmostEqual(got_var, var, delta=TOL)
                    self.assertAlmostEqual(got_es, es, delta=TOL)

    def test_input_preserved(self):
        for f in VERSIONS:
            with self.subTest(f.__name__):
                losses = list(CASE)
                f(losses, 0.8, 42)
                self.assertEqual(losses, CASE)

    def test_reproducible(self):
        for f in VERSIONS:
            with self.subTest(f.__name__):
                self.assertEqual(f(list(CASE), 0.8, 7), f(list(CASE), 0.8, 7))

    def test_versions_agree(self):
        for name, losses, alpha, _ in NUMERIC:
            with self.subTest(case=name):
                v1 = estimate_var_es_v1(list(losses), alpha, 42)
                v2 = estimate_var_es_v2(list(losses), alpha, 42)
                self.assertAlmostEqual(v1[0], v2[0], delta=TOL)
                self.assertAlmostEqual(v1[1], v2[1], delta=TOL)

    def test_invalid_inputs_raise(self):
        bad = [
            ([], 0.8, 42),                 # len < 2
            ([1.0], 0.8, 42),
            (CASE, 0.0, 42),               # alpha not strictly inside (0, 1)
            (CASE, 1.0, 42),
            (CASE, math.nan, 42),          # alpha not finite
            (CASE, math.inf, 42),
            ([1.0, math.nan], 0.5, 42),    # loss not finite
            ([1.0, math.inf], 0.5, 42),
            ([1, 2.0], 0.5, 42),           # loss not a float (decision: ints rejected)
            (CASE, 0.8, True),             # seed is a bool
            (CASE, 0.8, 1.5),              # seed not an int
            ([1.0, 2.0], 0.9, 42),         # k = ceil(1.8) = 2 = m: empty ES tail (decision)
        ]
        for f in VERSIONS:
            for losses, alpha, seed in bad:
                with self.subTest(f.__name__, losses=losses[:3], alpha=alpha, seed=seed):
                    with self.assertRaises(ValueError):
                        f(losses, alpha, seed)


def sorted_reference(losses, alpha):
    """Independent of both estimators: full sort, then the task's definition."""
    s = sorted(losses)
    m, k = len(s), math.ceil(alpha * len(s))
    return s[k - 1], math.fsum(s[k:]) / (m - k)


class TestDuplicateHeavy(unittest.TestCase):
    # Added in step 4. 100,000 losses from only five values: every order statistic
    # is repeated about 20,000 times, so A[k] has many equal neighbours after position k.
    def test_duplicates_100k_seed_42(self):
        losses = duplicate_losses(100_000, 42)
        expected = sorted_reference(losses, 0.8)
        results = [f(losses, 0.8, 42) for f in VERSIONS]
        for f, (var, es) in zip(VERSIONS, results):
            with self.subTest(f.__name__):
                self.assertAlmostEqual(var, expected[0], delta=TOL)
                self.assertAlmostEqual(es, expected[1], delta=TOL)
        self.assertEqual(results[0], results[1])   # same multiset, fsum: identical

    def test_normal_10k_against_sorted(self):
        losses = synthetic_losses(10_000, 42)
        expected = sorted_reference(losses, 0.8)
        for f in VERSIONS:
            with self.subTest(f.__name__):
                var, es = f(losses, 0.8, 42)
                self.assertAlmostEqual(var, expected[0], delta=TOL)
                self.assertAlmostEqual(es, expected[1], delta=TOL)


class TestGenerators(unittest.TestCase):
    def test_invalid_generator_inputs_raise(self):
        for gen in (synthetic_losses, duplicate_losses):
            for m, seed in ((-1, 42), (3, False)):
                with self.subTest(gen.__name__, m=m, seed=seed):
                    with self.assertRaises(ValueError):
                        gen(m, seed)

    def test_synthetic_deterministic(self):
        a = synthetic_losses(8, 42)
        self.assertEqual(a, synthetic_losses(8, 42))
        self.assertEqual(len(a), 8)
        for x in a:
            self.assertIs(type(x), float)
            self.assertTrue(math.isfinite(x))

    def test_duplicates_deterministic_and_repeated(self):
        a = duplicate_losses(1000, 42)
        self.assertEqual(a, duplicate_losses(1000, 42))
        self.assertEqual(len(a), 1000)
        self.assertTrue(set(a) <= set(DUPLICATE_VALUES))
        self.assertTrue(all(type(x) is float for x in a))

    def test_zero_length(self):
        self.assertEqual(synthetic_losses(0, 42), [])
        self.assertEqual(duplicate_losses(0, 42), [])


if __name__ == "__main__":
    unittest.main()
