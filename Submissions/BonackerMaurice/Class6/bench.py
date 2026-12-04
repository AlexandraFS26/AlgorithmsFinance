"""Class 6 benchmark: grid vs random accuracy and runtime per phase; writes results.csv. Run: python bench.py"""
import csv
import tracemalloc
from pathlib import Path
from time import perf_counter

from mc import grid_draws, normal_draws, price_call_mc_sums, price_call_mc_welford

CASE = (100.0, 100.0, 0.04, 0.2, 1.0)  # S0, K, r, sigma, T
SEED = 42
PRICERS = {"sums": price_call_mc_sums, "welford": price_call_mc_welford}


def main():
    rows = []
    # Accuracy: the same (Welford) pricer on grid draws and on random draws.
    for m in (10, 10**2, 10**3, 10**4, 10**5):
        rows.append(("grid", m, "", 1, "accuracy", "", *price_call_mc_welford(*CASE, grid_draws(m))))
        rows.append(("welford", m, SEED, 1, "accuracy", "", *price_call_mc_welford(*CASE, normal_draws(m, SEED))))
    # Runtime: draws are generated once per repeat, then both pricers estimate on the same list.
    for m in (10**3, 10**4, 10**5, 10**6):
        for rep in range(4):  # repeat 0 is the warm-up and is not kept
            t0 = perf_counter()
            z = list(normal_draws(m, SEED))
            t_draws = perf_counter() - t0
            for name, price in PRICERS.items():
                t0 = perf_counter()
                est, se = price(*CASE, z)
                t_est = perf_counter() - t0
                if rep:
                    rows += [(name, m, SEED, rep, "draws", t_draws, "", ""),
                             (name, m, SEED, rep, "estimate", t_est, est, se),
                             (name, m, SEED, rep, "total", t_draws + t_est, est, se)]
            del z  # free the draws before the next repeat builds a new list
    with open(Path(__file__).with_name("results.csv"), "w", newline="") as f:
        out = csv.writer(f)
        out.writerow(("version", "m", "seed", "repeat", "phase", "seconds", "estimate", "standard_error"))
        out.writerows(rows)
    # Memory at m = 10^6 (separate runs, tracemalloc slows Python down): streamed vs stored draws.
    for label, draws in (("generator", lambda: normal_draws(10**6, SEED)),
                         ("list", lambda: list(normal_draws(10**6, SEED)))):
        tracemalloc.start()
        price_call_mc_welford(*CASE, draws())
        print(f"peak traced bytes, {label}: {tracemalloc.get_traced_memory()[1]}")
        tracemalloc.stop()


if __name__ == "__main__":
    main()
