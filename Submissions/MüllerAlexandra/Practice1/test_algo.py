"""Tests written before the implementation. Expected values by hand (README, Hand trace).

Run: py -m unittest -v test_algo
"""

import unittest

from algo import algo_v1, algo_v2, make_data

VERSIONS = (algo_v1, algo_v2)   # every algorithm test runs on both versions


class TestAlgorithm(unittest.TestCase):
    def test_hand_trace(self):
        # EXAM: the worked example from the task/slides; expected value computed by hand.
        for f in VERSIONS:
            with self.subTest(f.__name__):
                self.assertAlmostEqual(f(...), ..., delta=1e-4)

    def test_edge_cases(self):
        # EXAM: empty / single / boundary inputs exactly as the task lists them.
        for f in VERSIONS:
            with self.subTest(f.__name__):
                self.assertEqual(f(...), ...)

    def test_invalid_inputs_raise(self):
        for f in VERSIONS:
            for bad in []:   # EXAM: one entry per invalid input named in the task
                with self.subTest(f.__name__, bad=bad):
                    with self.assertRaises(ValueError):
                        f(bad)

    def test_versions_agree(self):
        data = make_data(10_000, 3)
        self.assertEqual(algo_v1(data), algo_v2(data))   # EXAM: delta for floats


class TestData(unittest.TestCase):
    def test_same_seed_same_data(self):
        self.assertEqual(make_data(1000, 42), make_data(1000, 42))
        self.assertNotEqual(make_data(1000, 42), make_data(1000, 43))

    # EXAM: statistical checks (mean, variance, shares); tolerance = 4 standard
    # errors of the statistic, with the standard error written in a comment.


if __name__ == "__main__":
    unittest.main()
