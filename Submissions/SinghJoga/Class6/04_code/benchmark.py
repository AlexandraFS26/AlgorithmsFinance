import csv
from math import sqrt
from pathlib import Path
from statistics import median
import sys
from time import perf_counter

from price_call_mc import price_call_mc, price_call_mc_welford


sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "02_data"))
from draws import grid_draws, normal_draws


RUNNING_CASE = (100, 100, 0.04, 0.20, 1)
REFERENCE_PRICE = 9.9251
SEED = 42
RESULTS = Path(__file__).resolve().parent / "results" / "results.csv"
FIELDS = (
    "version", "m", "seed", "repeat", "phase", "seconds",
    "estimate", "standard_error", "absolute_error", "scaled_standard_error",
)


def result_row(version, m, seed, repeat, phase, seconds, estimate, standard_error):
    return (
        version, m, seed, repeat, phase, seconds, estimate, standard_error,
        abs(estimate - REFERENCE_PRICE), sqrt(m) * standard_error,
    )


def grid_comparison():
    for m in (10, 100, 1_000, 10_000, 100_000):
        for version, seed, draws in (
            ("welford", SEED, normal_draws(m, SEED)),
            ("grid", "", grid_draws(m)),
        ):
            estimate, standard_error = price_call_mc_welford(*RUNNING_CASE, draws)
            yield result_row(
                version, m, seed, "", "grid_comparison", "", estimate, standard_error
            )


def runtime_benchmark():
    versions = (("sums", price_call_mc), ("welford", price_call_mc_welford))
    phases = ("draw_generation", "estimation", "total")
    for m in (1_000, 10_000, 100_000, 1_000_000):
        draws = list(normal_draws(m, SEED))
        for _, price in versions:
            price(*RUNNING_CASE, draws)
        del draws

        samples = {version: [] for version, _ in versions}
        outcomes = {}
        for repeat in range(1, 4):
            start = perf_counter()
            draws = list(normal_draws(m, SEED))
            generation = perf_counter() - start

            # Alternate execution order while both estimators use the same list.
            order = versions if repeat % 2 else reversed(versions)
            for version, price in order:
                start = perf_counter()
                estimate, standard_error = price(*RUNNING_CASE, draws)
                estimation = perf_counter() - start

                times = (generation, estimation, generation + estimation)
                samples[version].append(times)
                outcomes[version] = (estimate, standard_error)
                for phase, seconds in zip(phases, times):
                    yield result_row(
                        version, m, SEED, repeat, phase, seconds, estimate, standard_error
                    )
            del draws

        for version, _ in versions:
            for phase, times in zip(phases, zip(*samples[version])):
                yield result_row(
                    version, m, SEED, "median", phase, median(times), *outcomes[version]
                )


def main():
    rows = [*grid_comparison(), *runtime_benchmark()]
    with RESULTS.open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(FIELDS)
        writer.writerows(rows)


if __name__ == "__main__":
    main()
