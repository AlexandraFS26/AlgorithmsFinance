"""Runtime and accuracy of both pricers and of grid draws. Writes results.csv.

Run: python benchmark.py   (about a minute; nothing is printed inside timed code)
"""

import csv
import statistics
import time
import tracemalloc

from mc import grid_draws, normal_draws, price_call_mc, price_call_mc_welford

CASE = (100.0, 100.0, 0.04, 0.20, 1.0)
SEED, REPEATS = 42, 3
VERSIONS = {"sums": price_call_mc, "welford": price_call_mc_welford}


def timed(f):
    t0 = time.perf_counter()
    out = f()
    return time.perf_counter() - t0, out


def main():
    rows = []
    # Runtime: generation, estimation on a pre-built list, and streamed total.
    for m in (10**3, 10**4, 10**5, 10**6):
        draws = list(normal_draws(m, SEED))
        for name, price in VERSIONS.items():
            phases = {
                "generate": lambda: list(normal_draws(m, SEED)),
                "estimate": lambda: price(*CASE, draws),
                "total": lambda: price(*CASE, normal_draws(m, SEED)),
            }
            for phase, f in phases.items():
                f()  # warm-up
                for rep in range(REPEATS):
                    sec, out = timed(f)
                    est, se = out if phase != "generate" else ("", "")
                    rows.append([name, m, SEED, rep, phase, sec, est, se])
    # Accuracy: grid vs random draws (seed 42), same unchanged pricer.
    for m in (10, 10**2, 10**3, 10**4, 10**5, 10**6):
        for name, draws in (("grid", grid_draws(m)), ("welford", normal_draws(m, SEED))):
            sec, (est, se) = timed(lambda: price_call_mc_welford(*CASE, draws))
            rows.append([name, m, SEED if name != "grid" else "", 0, "accuracy", sec, est, se])
    with open("results.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["version", "m", "seed", "repeat", "phase", "seconds", "estimate", "standard_error"])
        w.writerows(rows)

    # Memory at m = 1e6 (separate from timing): streamed generator vs stored list.
    with open("memory.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["version", "m", "input", "peak_traced_bytes"])
        for label in ("streamed", "stored"):
            tracemalloc.start()
            src = normal_draws(10**6, SEED) if label == "streamed" else list(normal_draws(10**6, SEED))
            price_call_mc_welford(*CASE, src)
            peak = tracemalloc.get_traced_memory()[1]
            tracemalloc.stop()
            w.writerow(["welford", 10**6, label, peak])

    totals = [r for r in rows if r[4] == "estimate"]
    for name in VERSIONS:
        for m in (10**3, 10**6):
            med = statistics.median(r[5] for r in totals if r[0] == name and r[1] == m)
            print(f"{name:8s} m={m:>8} estimate median {med:.4f} s  ({med / m * 1e9:.0f} ns per path)")


if __name__ == "__main__":
    main()
