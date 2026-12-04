"""Task-derived tests written before the pricing implementations."""

from __future__ import annotations

import math
import random
from statistics import NormalDist, mean, variance
from typing import Any, Callable, Iterable

import pytest

import pricing


PRICER_NAMES = ("price_call_mc", "price_call_mc_welford")
TRACE_DRAWS = (0.5, -1.0, 1.5, 0.0, -0.5)


def _market(settings: dict[str, Any], **overrides: float) -> dict[str, float]:
    """Build the task's running market case with optional changes."""
    market = {
        "S0": settings["spot"],
        "K": settings["strike"],
        "r": settings["risk_free_rate"],
        "sigma": settings["volatility"],
        "T": settings["maturity"],
    }
    market.update(overrides)
    return market


def _price(
    pricer_name: str,
    settings: dict[str, Any],
    draws: Iterable[float],
    **overrides: float,
) -> tuple[float, float]:
    """Call one required pricer with the shared task interface."""
    pricer: Callable[..., tuple[float, float]] = getattr(pricing, pricer_name)
    return pricer(**_market(settings, **overrides), draws=draws)


@pytest.mark.parametrize("pricer_name", PRICER_NAMES)
def test_five_draw_trace(pricer_name: str, settings: dict[str, Any]) -> None:
    # Rule: AlgorithmsFinance_Slides6-Lab.pdf, page 3.
    estimate, standard_error = _price(pricer_name, settings, TRACE_DRAWS)
    assert estimate == pytest.approx(10.0849, abs=1e-4)
    assert standard_error == pytest.approx(6.9217, abs=1e-4)


@pytest.mark.parametrize("pricer_name", PRICER_NAMES)
def test_equal_payoffs_have_zero_standard_error(
    pricer_name: str, settings: dict[str, Any]
) -> None:
    # Rule: AlgorithmsFinance_Slides6-Lab.pdf, pages 3-4.
    estimate, standard_error = _price(pricer_name, settings, [0.0] * 7)
    assert estimate == pytest.approx(1.9409, abs=1e-4)
    assert standard_error == 0.0


@pytest.mark.parametrize("pricer_name", PRICER_NAMES)
def test_extreme_strike_has_zero_value(
    pricer_name: str, settings: dict[str, Any]
) -> None:
    # Rule: AlgorithmsFinance_Slides6-Lab.pdf, page 3.
    assert _price(pricer_name, settings, TRACE_DRAWS, K=10**9) == (0.0, 0.0)


@pytest.mark.parametrize("pricer_name", PRICER_NAMES)
@pytest.mark.parametrize("draws", [(), (0.0,)])
def test_fewer_than_two_draws_raise_value_error(
    pricer_name: str, settings: dict[str, Any], draws: tuple[float, ...]
) -> None:
    # Rule: AlgorithmsFinance_Slides6-Lab.pdf, page 2; type assumption: spec.md.
    with pytest.raises(ValueError):
        _price(pricer_name, settings, draws)


@pytest.mark.parametrize("pricer_name", PRICER_NAMES)
@pytest.mark.parametrize("field", ["S0", "K", "sigma", "T"])
def test_nonpositive_market_input_raises_value_error(
    pricer_name: str, settings: dict[str, Any], field: str
) -> None:
    # Rule: AlgorithmsFinance_Slides6-Lab.pdf, page 2; type assumption: spec.md.
    with pytest.raises(ValueError):
        _price(pricer_name, settings, TRACE_DRAWS, **{field: 0.0})


@pytest.mark.parametrize("pricer_name", PRICER_NAMES)
def test_pricer_accepts_one_shot_iterable(
    pricer_name: str, settings: dict[str, Any]
) -> None:
    # Rule: AlgorithmsFinance_Slides6-Lab.pdf, page 2.
    draws = (value for value in TRACE_DRAWS)
    assert _price(pricer_name, settings, draws) == pytest.approx(
        _price(pricer_name, settings, TRACE_DRAWS), abs=1e-12
    )


@pytest.mark.parametrize("pricer_name", PRICER_NAMES)
def test_pricer_does_not_mutate_draw_list(
    pricer_name: str, settings: dict[str, Any]
) -> None:
    # Rule: AGENTS.md, Algorithm Requirements; case matrix C01.
    draws = list(TRACE_DRAWS)
    before = draws.copy()
    _price(pricer_name, settings, draws)
    assert draws == before


def test_black_scholes_running_case(settings: dict[str, Any]) -> None:
    # Rule: AlgorithmsFinance_Slides6-Lab.pdf, page 2.
    actual = pricing.black_scholes_call(**_market(settings))
    assert actual == pytest.approx(settings["black_scholes_reference"], abs=1e-4)


def test_normal_draws_repeat_for_same_seed(settings: dict[str, Any]) -> None:
    # Rule: AlgorithmsFinance_Slides6-Lab.pdf, page 3.
    first = list(pricing.normal_draws(1000, settings["random_seed"]))
    second = list(pricing.normal_draws(1000, settings["random_seed"]))
    assert first == second


def test_normal_draws_reject_zero_uniform(monkeypatch: pytest.MonkeyPatch) -> None:
    # Rule: AlgorithmsFinance_Slides6-Lab.pdf, page 2.
    uniforms = iter((0.0, 0.5, 0.75))
    calls = 0

    def scripted_random(_generator: random.Random) -> float:
        nonlocal calls
        calls += 1
        return next(uniforms)

    monkeypatch.setattr(random.Random, "random", scripted_random)
    draws = list(pricing.normal_draws(2, 0))
    assert draws == pytest.approx((0.0, NormalDist().inv_cdf(0.75)), abs=1e-12)
    assert calls == 3
    assert all(math.isfinite(value) for value in draws)


def test_normal_draw_distribution(settings: dict[str, Any]) -> None:
    # Rule: AlgorithmsFinance_Slides6-Lab.pdf, page 3; tolerances: case matrix C13.
    draws = list(
        pricing.normal_draws(
            settings["distribution_check_size"], settings["random_seed"]
        )
    )
    assert abs(mean(draws)) <= settings["mean_tolerance"]
    assert abs(variance(draws) - 1.0) <= settings["variance_tolerance"]
    share = sum(value < settings["confidence_z"] for value in draws) / len(draws)
    assert abs(share - settings["probability_1_96_reference"]) <= settings[
        "probability_1_96_tolerance"
    ]


def test_grid_draws_use_midpoints_in_order() -> None:
    # Rule: AlgorithmsFinance_Slides6-Lab.pdf, page 5.
    expected = (NormalDist().inv_cdf(0.25), NormalDist().inv_cdf(0.75))
    assert tuple(pricing.grid_draws(2)) == pytest.approx(expected, abs=1e-12)


@pytest.mark.parametrize("pricer_name", PRICER_NAMES)
def test_confidence_interval_coverage(
    pricer_name: str, settings: dict[str, Any]
) -> None:
    # Rule: AlgorithmsFinance_Slides6-Lab.pdf, page 3.
    covered = 0
    for seed in range(settings["coverage_seed_start"], settings["coverage_seed_end"] + 1):
        draws = pricing.normal_draws(settings["coverage_sample_size"], seed)
        estimate, standard_error = _price(pricer_name, settings, draws)
        radius = settings["confidence_z"] * standard_error
        if estimate - radius <= settings["black_scholes_reference"] <= estimate + radius:
            covered += 1
    assert settings["coverage_minimum"] <= covered <= settings["coverage_maximum"]


def test_pricer_versions_agree_on_fixed_draws(settings: dict[str, Any]) -> None:
    # Rule: AlgorithmsFinance_Slides6-Lab.pdf, page 4; case matrix C18.
    sums_result = _price("price_call_mc", settings, TRACE_DRAWS)
    welford_result = _price("price_call_mc_welford", settings, TRACE_DRAWS)
    assert sums_result == pytest.approx(welford_result, abs=1e-12)

