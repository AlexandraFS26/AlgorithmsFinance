"""Tests written before the sorters. Expected values by hand (task table, Slides4 slide 15).

Run: py -m unittest -v test_practice2
"""

import math
import unittest

from practice2 import randomized_quicksort_v1, randomized_quicksort_v2, synthetic_values

VERSIONS = (randomized_quicksort_v1, randomized_quicksort_v2)   # every sorter test runs on both
RUNNING = [7.0, 2.0, 11.0, 4.0]
SEED = 42

# Every valid case of the task's table: (input, expected sorted output by hand).
VALID_CASES = [
    (RUNNING, [2.0, 4.0, 7.0, 11.0]),
    ([], []),
    ([5.0], [5.0]),
    ([4.0, 3.0, 2.0, 1.0], [1.0, 2.0, 3.0, 4.0]),
    ([3.0, 3.0, 3.0, 3.0], [3.0, 3.0, 3.0, 3.0]),
    ([2.0, -1.0, 2.0, 0.0, -1.0], [-1.0, -1.0, 0.0, 2.0, 2.0]),   # two -1, one 0, two 2
]


class TestSorters(unittest.TestCase):
    def test_running_case(self):
        # Hand trace (slide 15): pivot 4 -> 3 comparisons, then pivot 7 on (7, 11) -> 1; total 4.
        # Any pivot path on 4 distinct values: at least 3, at most 3 + 2 + 1 = 6.
        for f in VERSIONS:
            for seed in range(1, 21):
                with self.subTest(f.__name__, seed=seed):
                    out, c = f(list(RUNNING), seed)
                    self.assertEqual(out, [2.0, 4.0, 7.0, 11.0])
                    self.assertTrue(3 <= c <= 6, c)

    def test_running_case_mean_count_is_29_over_6(self):
        # Slide 15: E[C_4] = 2*5*H_4 - 16 = 29/6. By hand C_4 is 4, 5, 6 with probability
        # 1/2, 1/6, 1/3, variance 29/36; over 10,000 seeds se = sqrt(29/36/10,000) = 0.009,
        # tolerance 4 se = 0.036.
        for f in VERSIONS:
            with self.subTest(f.__name__):
                mean = sum(f(RUNNING, s)[1] for s in range(1, 10_001)) / 10_000
                self.assertAlmostEqual(mean, 29 / 6, delta=0.036)

    def test_empty_and_one_value(self):
        # No partition happens, so no pivot comparison.
        for f in VERSIONS:
            with self.subTest(f.__name__):
                self.assertEqual(f([], SEED), ([], 0))
                self.assertEqual(f([5.0], SEED), ([5.0], 0))

    def test_reversed_values(self):
        for f in VERSIONS:
            for seed in range(1, 21):
                with self.subTest(f.__name__, seed=seed):
                    out, c = f([4.0, 3.0, 2.0, 1.0], seed)
                    self.assertEqual(out, [1.0, 2.0, 3.0, 4.0])
                    self.assertTrue(3 <= c <= 6, c)

    def test_all_equal_revision_check(self):
        # v1 (two-way, keys < p go left): every equal key goes right, parts 3, 2, 1 -> 6.
        # v2 (three-way): the other 3 keys are compared once and grouped with the pivot -> 3.
        for f, expected in ((randomized_quicksort_v1, 6), (randomized_quicksort_v2, 3)):
            for seed in range(1, 6):
                with self.subTest(f.__name__, seed=seed):
                    self.assertEqual(f([3.0, 3.0, 3.0, 3.0], seed), ([3.0, 3.0, 3.0, 3.0], expected))

    def test_mixed_duplicates(self):
        for f in VERSIONS:
            for seed in range(1, 21):
                with self.subTest(f.__name__, seed=seed):
                    self.assertEqual(f([2.0, -1.0, 2.0, 0.0, -1.0], seed)[0], [-1.0, -1.0, 0.0, 2.0, 2.0])

    def test_input_preserved(self):
        for f in VERSIONS:
            with self.subTest(f.__name__):
                values = list(RUNNING)
                f(values, SEED)
                self.assertEqual(values, [7.0, 2.0, 11.0, 4.0])

    def test_reproducible(self):
        data = synthetic_values(1000, 7, False)
        for f in VERSIONS:
            for values in (RUNNING, data):
                with self.subTest(f.__name__, m=len(values)):
                    self.assertEqual(f(values, SEED), f(values, SEED))

    def test_versions_agree(self):
        for values, expected in VALID_CASES:
            with self.subTest(values=values):
                out1, out2 = randomized_quicksort_v1(values, SEED)[0], randomized_quicksort_v2(values, SEED)[0]
                self.assertEqual(out1, out2)
                self.assertEqual(out1, expected)

    def test_matches_sorted_reference(self):
        # sorted() is an independent reference; the code under test never calls it.
        for duplicates in (False, True):
            for seed in range(1, 6):
                data = synthetic_values(1000, seed, duplicates)
                for f in VERSIONS:
                    with self.subTest(f.__name__, duplicates=duplicates, seed=seed):
                        self.assertEqual(f(data, seed)[0], sorted(data))

    def test_scenario_ordering_identical(self):
        # Further task part: m = 100,000, seed 42, duplicate-heavy; both versions sort copies of the
        # same list and must return the identical list (sorted() as independent reference).
        data = synthetic_values(100_000, 42, True)
        out1 = randomized_quicksort_v1(data, 42)[0]
        out2 = randomized_quicksort_v2(data, 42)[0]
        self.assertEqual(out1, out2)
        self.assertEqual(out2, sorted(data))

    def test_invalid_inputs_raise(self):
        bad = [
            ([1.0, math.nan], SEED),
            ([1.0, math.inf], SEED),
            ([1.0, -math.inf], SEED),
            ([1.0, 2], SEED),          # int item
            ([1.0, True], SEED),       # bool item
            ([1.0, 2.0], True),        # bool seed
            ([1.0, 2.0], 1.5),         # non-int seed
        ]
        for f in VERSIONS:
            for values, seed in bad:
                with self.subTest(f.__name__, values=values, seed=seed):
                    with self.assertRaises(ValueError):
                        f(values, seed)


class TestSyntheticValues(unittest.TestCase):
    def test_invalid_inputs_raise(self):
        for args in [(-1, SEED, True), (4, False, True), (4, SEED, 1), (4, 1.5, True),
                     (2.5, SEED, True), (True, SEED, True)]:
            with self.subTest(args=args):
                with self.assertRaises(ValueError):
                    synthetic_values(*args)

    def test_duplicates_deterministic(self):
        a = synthetic_values(8, 42, True)
        self.assertEqual(a, synthetic_values(8, 42, True))
        self.assertEqual(len(a), 8)
        for x in a:
            self.assertIs(type(x), float)
            self.assertTrue(math.isfinite(x))
            self.assertIn(x, {-2.0, -1.0, 0.0, 1.0, 2.0})

    def test_normal_deterministic_finite_in_range(self):
        a = synthetic_values(1000, 42, False)
        self.assertEqual(a, synthetic_values(1000, 42, False))
        self.assertNotEqual(a, synthetic_values(1000, 43, False))
        self.assertEqual(len(a), 1000)
        for x in a:
            self.assertIs(type(x), float)
            self.assertTrue(-1_000_000.0 <= x <= 1_000_000.0)

    def test_zero_values(self):
        self.assertEqual(synthetic_values(0, SEED, True), [])
        self.assertEqual(synthetic_values(0, SEED, False), [])


if __name__ == "__main__":
    unittest.main()
