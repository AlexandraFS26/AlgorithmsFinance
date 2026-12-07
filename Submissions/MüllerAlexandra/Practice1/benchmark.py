"""Runtime (and accuracy) of both versions. Writes results.csv; prints medians.

Run: py benchmark.py
Timing rules: time.perf_counter, one warm-up, REPEATS repeats, every repeat saved,
median reported; data generation, tests, printing and file writing are not timed.
"""

import csv
import statistics
import time
import tracemalloc

from algo import algo_v1, algo_v2, make_data

SIZES = (10**3, 10**4, 10**5, 10**6)   # EXAM: the sizes the task prescribes
SEED, REPEATS = 42, 3                  # EXAM: as prescribed
VERSIONS = {"v1": algo_v1, "v2": algo_v2}


def timed(f):
    t0 = time.perf_counter()
    out = f()
    return time.perf_counter() - t0, out


def main():
    rows = []
    for n in SIZES:
        data = make_data(n, SEED)          # same data for both versions, built outside timing
        for name, algo in VERSIONS.items():
            phases = {
                "generate": lambda: make_data(n, SEED),
                "run": lambda: algo(data),
            }                              # EXAM: add/rename phases as the task asks
            for phase, f in phases.items():
                f()                        # warm-up
                for rep in range(REPEATS):
                    sec, out = timed(f)
                    result = out if phase == "run" else ""
                    rows.append([name, n, SEED, rep, phase, sec, result])
    with open("results.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["version", "n", "seed", "repeat", "phase", "seconds", "result"])  # EXAM: task's columns
        w.writerows(rows)

    for name in VERSIONS:
        for n in SIZES:
            med = statistics.median(r[5] for r in rows if r[0] == name and r[1] == n and r[4] == "run")
            print(f"{name:4} n={n:>8} run median {med:.4f} s  ({med / n * 1e9:.0f} ns per item)")


def peak_bytes(f):
    """Peak traced bytes of one call, measured separately from timing (optional)."""
    tracemalloc.start()
    f()
    peak = tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()
    return peak


if __name__ == "__main__":
    main()
