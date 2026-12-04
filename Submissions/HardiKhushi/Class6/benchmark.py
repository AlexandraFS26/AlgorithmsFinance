"""Run from this folder: python3 -B benchmark.py > results/results.csv.

Raw CSV goes to standard output; median timings go to standard error.
Accuracy rows use Welford and have blank runtimes. Version 'grid' means
midpoint-grid draws with no seed. Timed versions share each generated list.
Each repeat's total is generation plus estimation; medians use all repeats.
Grid's reported SE divides payoff sample deviation by sqrt(m); it does not
estimate the deterministic integration error or justify confidence intervals.
Repeating a deterministic grid across seeds repeats the same interval.
A 12-dimensional grid with 10 values per dimension needs 10**12 points;
quasi-Monte Carlo distributes points without constructing the full grid.
"""

import csv
import sys
from math import sqrt
from statistics import median
from time import perf_counter

from data_generator import grid_draws, normal_draws
from pricing import price_call_mc, price_call_mc_sums


def main():
    params = (100, 100, 0.04, 0.20, 1)
    pricers = (("sums", price_call_mc_sums), ("Welford", price_call_mc))
    phases = ("generation", "estimation", "total")
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(("version", "m", "seed", "repeat", "phase", "seconds",
                     "estimate", "standard_error", "absolute_error",
                     "scaled_standard_error"))
    for m in (10, 100, 1_000, 10_000, 100_000):
        for version, seed, draws in (
            ("Welford", 42, normal_draws(m, 42)),
            ("grid", "", grid_draws(m)),
        ):
            estimate, error = price_call_mc(*params, draws)
            writer.writerow((version, m, seed, 1, "accuracy", "", estimate,
                             error, abs(estimate - 9.9251), sqrt(m) * error))

    print("m,version,generation_median_seconds,estimation_median_seconds,"
          "total_median_seconds,estimation_seconds_per_path", file=sys.stderr)
    for m in (1_000, 10_000, 100_000, 1_000_000):
        draws = list(normal_draws(m, 42))
        for _, pricer in pricers:
            pricer(*params, draws)
        del draws
        timings = {version: [] for version, _ in pricers}
        for repeat in range(1, 4):
            start = perf_counter()
            draws = list(normal_draws(m, 42))
            generation_seconds = perf_counter() - start
            for version, pricer in pricers:
                start = perf_counter()
                estimate, error = pricer(*params, draws)
                estimation_seconds = perf_counter() - start
                sample = (generation_seconds, estimation_seconds,
                          generation_seconds + estimation_seconds)
                timings[version].append(sample)
                for phase, seconds in zip(phases, sample):
                    writer.writerow((version, m, 42, repeat, phase, seconds,
                                     estimate, error, abs(estimate - 9.9251),
                                     sqrt(m) * error))
            # Release the previous list outside the next generation timer.
            del draws
        for version, samples in timings.items():
            medians = [median(sample[i] for sample in samples) for i in range(3)]
            print(m, version, *medians, medians[1] / m, sep=",", file=sys.stderr)


if __name__ == "__main__":
    main()
