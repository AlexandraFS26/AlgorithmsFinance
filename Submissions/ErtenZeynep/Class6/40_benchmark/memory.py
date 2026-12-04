"""Separate peak-memory measurements for streamed and stored draws."""

from __future__ import annotations

import csv
import tracemalloc
from pathlib import Path
from typing import Any

from config_loader import load_config
from draws import normal_draws
from pricing import price_call_mc_welford


PROJECT_ROOT = Path(__file__).parents[1]
CONFIG_PATH = PROJECT_ROOT / "00_config" / "config.yaml"
OUTPUT_PATH = PROJECT_ROOT / "50_results" / "raw" / "memory.csv"


def _market_arguments(settings: dict[str, Any]) -> tuple[float, ...]:
    """Return market arguments in the shared pricer order."""
    return (
        settings["spot"],
        settings["strike"],
        settings["risk_free_rate"],
        settings["volatility"],
        settings["maturity"],
    )


def _measure(
    settings: dict[str, Any], storage: str
) -> tuple[tuple[float, float], int]:
    """Measure one storage mode in an isolated tracemalloc run."""
    m = settings["memory_measurement_size"]
    seed = settings["random_seed"]
    tracemalloc.start()
    try:
        generated = normal_draws(m, seed)
        draws = list(generated) if storage == "list" else generated
        result = price_call_mc_welford(*_market_arguments(settings), draws)
        _, peak_bytes = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()
    return result, peak_bytes


def main() -> None:
    """Write streamed and stored peak traced bytes to a separate raw file."""
    settings = load_config(CONFIG_PATH)
    rows: list[dict[str, Any]] = []
    results: list[tuple[float, float]] = []
    for storage in ("generator", "list"):
        result, peak_bytes = _measure(settings, storage)
        results.append(result)
        rows.append(
            {
                "storage": storage,
                "m": settings["memory_measurement_size"],
                "seed": settings["random_seed"],
                "peak_traced_bytes": peak_bytes,
                "estimate": result[0],
                "standard_error": result[1],
            }
        )

    if results[0] != results[1]:
        raise RuntimeError("streamed and stored draws produced different results")

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with OUTPUT_PATH.open("w", encoding="utf-8", newline="") as output_file:
        writer = csv.DictWriter(output_file, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    main()

