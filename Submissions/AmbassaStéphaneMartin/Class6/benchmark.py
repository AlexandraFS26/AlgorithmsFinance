"""Local lab benchmark: one warm-up, three repeats, seed 42, standard library."""

import csv
from math import sqrt
from pathlib import Path
from statistics import median
from time import perf_counter

from draws import grid_draws, normal_draws
from pricing import black_scholes_call, price_call_mc, price_call_mc_welford


CASE = dict(S0=100, K=100, r=0.04, sigma=0.20, T=1)


def measure(pricer, make_draws):
    """Time generation, estimation on a list, and a fresh combined call."""
    start = perf_counter()
    draws = list(make_draws())
    generation_seconds = perf_counter() - start

    start = perf_counter()
    result = pricer(**CASE, draws=draws)
    estimation_seconds = perf_counter() - start
    del draws  # Release the previous list outside the next timed region.

    start = perf_counter()
    draws = list(make_draws())
    total_result = pricer(**CASE, draws=draws)
    total_seconds = perf_counter() - start

    return (
        ("generation", generation_seconds, None),
        ("estimation", estimation_seconds, result),
        ("total", total_seconds, total_result),
    )


def main():
    output = Path(__file__).resolve().parent / "data" / "benchmark_raw.csv"
    if output.exists():
        raise FileExistsError(f"Preserve or rename the previous run first: {output}")
    reference = black_scholes_call(**CASE)
    rows = []
    for m in (1_000, 10_000, 100_000, 1_000_000):
        for version, pricer in (("sums", price_call_mc),
                                ("welford", price_call_mc_welford),
                                ("grid", price_call_mc_welford)):
            make_draws = (lambda: grid_draws(m)) if version == "grid" else (
                lambda: normal_draws(m, seed=42)
            )
            for repeat in range(4):  # Repeat 0 is the warm-up, excluded from medians.
                for phase, seconds, result in measure(pricer, make_draws):
                    estimate, standard_error = result if result is not None else (None, None)
                    rows.append(dict(
                        version=version, m=m, seed="" if version == "grid" else 42,
                        repeat=repeat, phase=phase, seconds=seconds,
                        estimate=estimate, standard_error=standard_error,
                        absolute_error_lab=None if result is None else abs(estimate - 9.9251),
                        absolute_error_bs=None if result is None else abs(estimate - reference),
                        sqrt_m_standard_error=None if result is None else sqrt(m) * standard_error,
                        seconds_per_draw=seconds / m,
                    ))

    with output.open("x", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

    print("Median seconds over three repeats; warm-up excluded:")
    print("version   m          generation   estimation   total       error(BS)    sqrt(m)*SE")
    for m in (1_000, 10_000, 100_000, 1_000_000):
        for version in ("sums", "welford", "grid"):
            selected = [r for r in rows if r["m"] == m and r["version"] == version
                        and r["repeat"] > 0]
            times = {phase: median(r["seconds"] for r in selected if r["phase"] == phase)
                     for phase in ("generation", "estimation", "total")}
            accuracy = next(r for r in selected if r["phase"] == "estimation")
            print(f"{version:<9} {m:<10} {times['generation']:<12.6f}"
                  f" {times['estimation']:<12.6f} {times['total']:<11.6f}"
                  f" {accuracy['absolute_error_bs']:<12.6g}"
                  f" {accuracy['sqrt_m_standard_error']:.4f}")
    print(f"Raw measurements: {output}")
    print("Grid standard errors are not Monte Carlo uncertainty estimates.")


if __name__ == "__main__":
    main()
