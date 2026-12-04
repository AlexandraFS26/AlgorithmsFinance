"""Run the Class 6 experiments and save the raw results next to this file."""

import csv
import tracemalloc
from collections import defaultdict
from math import sqrt
from pathlib import Path
from statistics import median
from time import perf_counter

from draws import grid_draws, normal_draws
from price_call_mc import price_call_mc, price_call_mc_welford


PARAMETERS = (100, 100, 0.04, 0.20, 1)
SEED = 42
REFERENCE = 9.9251
PRICERS = (("sums", price_call_mc), ("welford", price_call_mc_welford))
HEADER = (
    "version", "m", "seed", "repeat", "phase", "seconds", "estimate",
    "standard_error", "absolute_error", "scaled_standard_error",
    "peak_traced_bytes",
)


def accuracy(result, m):
    estimate, se = result
    return estimate, se, abs(estimate - REFERENCE), sqrt(m) * se


def timing_rows(m, repeat):
    """Share one list between the two estimators and time their calls separately."""
    start = perf_counter()
    draws = list(normal_draws(m, SEED))
    generation = perf_counter() - start

    rows = []
    pricers = PRICERS if repeat % 2 else PRICERS[::-1]
    for version, price in pricers:
        start = perf_counter()
        result = price(*PARAMETERS, draws)
        estimation = perf_counter() - start
        prefix = (version, m, SEED, repeat)
        metrics = accuracy(result, m)
        rows.extend((
            (*prefix, "generation", generation, None, None, None, None),
            (*prefix, "estimation", estimation, *metrics),
            (*prefix, "total", generation + estimation, *metrics),
        ))
    return rows


def memory_row(stored):
    """Measure peak Python allocations, including input creation and estimation."""
    m = 1_000_000
    phase = "memory_list" if stored else "memory_generator"
    tracemalloc.start()
    try:
        draws = normal_draws(m, SEED)
        if stored:
            draws = list(draws)
        result = price_call_mc_welford(*PARAMETERS, draws)
        _, peak = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()
    return ("welford", m, SEED, 1, phase, None, *accuracy(result, m), peak)


def main():
    timing_rows(1_000, 1)  # Warm up both pricers and the generator.
    timings = [
        row
        for m in (1_000, 10_000, 100_000, 1_000_000)
        for repeat in range(1, 4)
        for row in timing_rows(m, repeat)
    ]

    convergence = []
    for m in (10, 100, 1_000, 10_000, 100_000):
        for version, seed, draws in (
            ("welford", SEED, normal_draws(m, SEED)),
            ("grid", None, grid_draws(m)),
        ):
            result = price_call_mc_welford(*PARAMETERS, draws)
            convergence.append((version, m, seed, None, "accuracy", None, *accuracy(result, m)))

    memory = [memory_row(stored) for stored in (False, True)]
    output = Path(__file__).with_name("results.csv")
    with output.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(HEADER)
        writer.writerows((*row, None) for row in timings + convergence)
        writer.writerows(memory)

    grouped = defaultdict(list)
    for version, m, _, _, phase, seconds, *_ in timings:
        grouped[version, m, phase].append(seconds)
    print("m version generation_s estimation_s total_s (medians)")
    for m in (1_000, 10_000, 100_000, 1_000_000):
        for version, _ in PRICERS:
            medians = (median(grouped[version, m, phase])
                       for phase in ("generation", "estimation", "total"))
            print(m, version, *(f"{value:.6f}" for value in medians))


if __name__ == "__main__":
    main()
