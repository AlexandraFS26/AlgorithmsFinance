"""Run from this folder: python3 -B benchmark.py > results/results.csv.

Both sampling methods use Welford. Version 'grid' means midpoint-grid draws;
its seed and unmeasured runtime are blank. Raw rows go to standard output.
Grid's reported SE divides payoff sample deviation by sqrt(m); it does not
estimate the deterministic integration error or justify confidence intervals.
Repeating a deterministic grid across seeds repeats the same interval.
A 12-dimensional grid with 10 values per dimension needs 10**12 points;
quasi-Monte Carlo distributes points without constructing the full grid.
"""

import csv
import sys

from data_generator import grid_draws, normal_draws
from pricing import price_call_mc


def main():
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(("version", "m", "seed", "repeat", "phase", "seconds",
                     "estimate", "standard_error", "absolute_error"))
    for m in (10, 100, 1_000, 10_000, 100_000):
        for version, seed, draws in (
            ("Welford", 42, normal_draws(m, 42)),
            ("grid", "", grid_draws(m)),
        ):
            estimate, error = price_call_mc(100, 100, 0.04, 0.20, 1, draws)
            writer.writerow((version, m, seed, 1, "accuracy", "", estimate,
                             error, abs(estimate - 9.9251)))


if __name__ == "__main__":
    main()
