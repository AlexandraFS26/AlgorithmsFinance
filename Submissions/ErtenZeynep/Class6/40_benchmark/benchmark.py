"""Reproducible runtime and accuracy measurements for the required pricers."""

from __future__ import annotations

import csv
from collections.abc import Callable, Iterable
from pathlib import Path
from time import perf_counter
from typing import Any

from config_loader import load_config
from draws import grid_draws, normal_draws
from pricing import price_call_mc, price_call_mc_welford


PROJECT_ROOT = Path(__file__).parents[1]
CONFIG_PATH = PROJECT_ROOT / "00_config" / "config.yaml"
OUTPUT_PATH = PROJECT_ROOT / "50_results" / "raw" / "benchmark.csv"
CSV_FIELDS = (
    "version",
    "m",
    "seed",
    "repeat",
    "phase",
    "seconds",
    "estimate",
    "standard_error",
)

Pricer = Callable[
    [float, float, float, float, float, Iterable[float]], tuple[float, float]
]


def _market_arguments(settings: dict[str, Any]) -> tuple[float, ...]:
    """Return market arguments in the shared pricer order."""
    return (
        settings["spot"],
        settings["strike"],
        settings["risk_free_rate"],
        settings["volatility"],
        settings["maturity"],
    )


def _row(
    version: str,
    m: int,
    seed: int | None,
    repeat: int,
    phase: str,
    seconds: float | None,
    result: tuple[float, float] | None,
) -> dict[str, Any]:
    """Build one raw CSV record without deriving summary statistics."""
    estimate, standard_error = result if result is not None else (None, None)
    return {
        "version": version,
        "m": m,
        "seed": seed,
        "repeat": repeat,
        "phase": phase,
        "seconds": seconds,
        "estimate": estimate,
        "standard_error": standard_error,
    }


def _warm_up(settings: dict[str, Any], pricers: dict[str, Pricer]) -> None:
    """Warm generation and both estimators outside recorded timings."""
    warmup_size = min(settings["benchmark_sizes"])
    for _ in range(settings["warmup_runs"]):
        generated = list(normal_draws(warmup_size, settings["random_seed"]))
        for pricer in pricers.values():
            pricer(*_market_arguments(settings), generated)


def _runtime_rows(settings: dict[str, Any]) -> list[dict[str, Any]]:
    """Measure generation and estimation while alternating pricer order."""
    pricers: dict[str, Pricer] = {
        "sums": price_call_mc,
        "welford": price_call_mc_welford,
    }
    _warm_up(settings, pricers)
    rows: list[dict[str, Any]] = []

    for m in settings["benchmark_sizes"]:
        for repeat in range(1, settings["timing_repeats"] + 1):
            order = ("sums", "welford") if repeat % 2 else ("welford", "sums")
            for version in order:
                generation_start = perf_counter()
                generated = list(normal_draws(m, settings["random_seed"]))
                generation_seconds = perf_counter() - generation_start

                estimation_start = perf_counter()
                result = pricers[version](*_market_arguments(settings), generated)
                estimation_seconds = perf_counter() - estimation_start

                rows.append(
                    _row(
                        version,
                        m,
                        settings["random_seed"],
                        repeat,
                        "generation",
                        generation_seconds,
                        None,
                    )
                )
                rows.append(
                    _row(
                        version,
                        m,
                        settings["random_seed"],
                        repeat,
                        "estimation",
                        estimation_seconds,
                        result,
                    )
                )
                rows.append(
                    _row(
                        version,
                        m,
                        settings["random_seed"],
                        repeat,
                        "total",
                        generation_seconds + estimation_seconds,
                        result,
                    )
                )
    return rows


def _accuracy_rows(settings: dict[str, Any]) -> list[dict[str, Any]]:
    """Record random and grid estimates for the task's accuracy comparison."""
    rows: list[dict[str, Any]] = []
    market = _market_arguments(settings)
    for m in settings["grid_sizes"]:
        random_result = price_call_mc_welford(
            *market, normal_draws(m, settings["random_seed"])
        )
        grid_result = price_call_mc_welford(*market, grid_draws(m))
        rows.append(
            _row(
                "welford",
                m,
                settings["random_seed"],
                1,
                "accuracy",
                None,
                random_result,
            )
        )
        rows.append(_row("grid", m, None, 1, "accuracy", None, grid_result))
    return rows


def main() -> None:
    """Run required measurements and replace the single raw results CSV."""
    settings = load_config(CONFIG_PATH)
    rows = _runtime_rows(settings) + _accuracy_rows(settings)
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with OUTPUT_PATH.open("w", encoding="utf-8", newline="") as output_file:
        writer = csv.DictWriter(output_file, fieldnames=CSV_FIELDS)
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    main()

