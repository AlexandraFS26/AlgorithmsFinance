"""Independent lab expectations; see data/hand_checks.txt for the arithmetic."""

import unittest

from draws import normal_draws
from pricing import black_scholes_call, price_call_mc


CASE = dict(S0=100, K=100, r=0.04, sigma=0.20, T=1)
TRACE_DRAWS = (0.5, -1.0, 1.5, 0.0, -0.5)
KNOWN_CALL = 9.9251


class TestCallPricing(unittest.TestCase):
    def test_five_draw_hand_trace(self):
        estimate, standard_error = price_call_mc(**CASE, draws=TRACE_DRAWS)
        self.assertAlmostEqual(estimate, 10.0849, delta=0.0001)
        self.assertAlmostEqual(standard_error, 6.9217, delta=0.0001)

    def test_accepts_a_one_pass_iterator(self):
        estimate, standard_error = price_call_mc(**CASE, draws=iter(TRACE_DRAWS))
        self.assertAlmostEqual(estimate, 10.0849, delta=0.0001)
        self.assertAlmostEqual(standard_error, 6.9217, delta=0.0001)

    def test_seven_identical_draws_have_zero_standard_error(self):
        estimate, standard_error = price_call_mc(**CASE, draws=[0.0] * 7)
        self.assertAlmostEqual(estimate, 1.9409, delta=0.0001)
        self.assertEqual(standard_error, 0.0)

    def test_zero_draws_with_higher_strike_have_zero_payoff(self):
        case = dict(CASE, K=109)
        self.assertEqual(price_call_mc(**case, draws=[0.0] * 7), (0.0, 0.0))

    def test_fewer_than_two_draws_is_an_error(self):
        for draws in ([], [0.5]):
            with self.subTest(draws=draws), self.assertRaises(ValueError):
                price_call_mc(**CASE, draws=draws)

    def test_nonpositive_model_inputs_are_errors(self):
        for name in ("S0", "K", "sigma", "T"):
            for value in (0, -1):
                case = dict(CASE, **{name: value})
                with self.subTest(parameter=name, value=value):
                    with self.assertRaises(ValueError):
                        price_call_mc(**case, draws=TRACE_DRAWS)

    def test_black_scholes_known_answer(self):
        self.assertAlmostEqual(black_scholes_call(**CASE), KNOWN_CALL, delta=0.0001)

    def test_same_seed_reproduces_price_and_standard_error(self):
        first = price_call_mc(**CASE, draws=normal_draws(1_000, 42))
        second = price_call_mc(**CASE, draws=normal_draws(1_000, 42))
        self.assertEqual(first, second)

    def test_approximate_95_percent_interval_coverage(self):
        covered = 0
        for seed in range(1, 201):
            estimate, standard_error = price_call_mc(**CASE, draws=normal_draws(1_000, seed))
            covered += abs(estimate - KNOWN_CALL) <= 1.96 * standard_error
        # The lab specifies this range; coverage is not exactly 190 of 200.
        self.assertGreaterEqual(covered, 184)
        self.assertLessEqual(covered, 196)


if __name__ == "__main__":
    unittest.main()
