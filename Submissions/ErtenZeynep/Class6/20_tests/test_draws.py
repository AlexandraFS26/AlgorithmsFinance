"""Task-derived tests for synthetic draws, separate from the estimator."""

from __future__ import annotations

import math
import random
from statistics import NormalDist, mean, variance
from typing import Any

import pytest

from draws import grid_draws, normal_draws


def test_normal_draws_repeat_for_same_seed(settings: dict[str, Any]) -> None:
    # Rule: AlgorithmsFinance_Slides6-Lab.pdf, page 3.
    first = list(normal_draws(1000, settings["random_seed"]))
    second = list(normal_draws(1000, settings["random_seed"]))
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
    generated = list(normal_draws(2, 0))
    assert generated == pytest.approx(
        (0.0, NormalDist().inv_cdf(0.75)), abs=1e-12
    )
    assert calls == 3
    assert all(math.isfinite(value) for value in generated)


def test_normal_draw_distribution(settings: dict[str, Any]) -> None:
    # Rule: AlgorithmsFinance_Slides6-Lab.pdf, page 3; tolerances: case matrix C13.
    generated = list(
        normal_draws(
            settings["distribution_check_size"], settings["random_seed"]
        )
    )
    assert abs(mean(generated)) <= settings["mean_tolerance"]
    assert abs(variance(generated) - 1.0) <= settings["variance_tolerance"]
    share = sum(value < settings["confidence_z"] for value in generated) / len(
        generated
    )
    assert abs(share - settings["probability_1_96_reference"]) <= settings[
        "probability_1_96_tolerance"
    ]


def test_grid_draws_use_midpoints_in_order() -> None:
    # Rule: AlgorithmsFinance_Slides6-Lab.pdf, page 5.
    expected = (NormalDist().inv_cdf(0.25), NormalDist().inv_cdf(0.75))
    assert tuple(grid_draws(2)) == pytest.approx(expected, abs=1e-12)

