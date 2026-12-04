"""Apply the unchanged original pricing tests to the Welford revision."""

import unittest
from unittest.mock import patch

import test_pricing
from pricing import price_call_mc_welford


class TestWelfordPricing(test_pricing.TestCallPricing):
    def setUp(self):
        replacement = patch("test_pricing.price_call_mc", price_call_mc_welford)
        replacement.start()
        self.addCleanup(replacement.stop)


class TestWelfordStability(unittest.TestCase):
    def test_long_constant_sample_has_zero_standard_error(self):
        estimate, standard_error = price_call_mc_welford(
            **test_pricing.CASE, draws=(0.0 for _ in range(100_000))
        )
        self.assertAlmostEqual(estimate, 1.9409, delta=0.0001)
        self.assertEqual(standard_error, 0.0)
