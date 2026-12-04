import csv
import platform
import statistics
import sys
import tracemalloc
from math import log, sqrt
from time import perf_counter

from mc import (black_scholes_call, grid_draws, normal_draws,
                price_call_mc_sums, price_call_mc_welford)

P = dict(S0=100, K=100, r=0.04, sigma=0.2, T=1)
SEED, REPEATS = 42, 3
# version -> (pricer, draw generator factory); "grid" is the sums pricer on grid draws
VERSIONS = {"sums": (price_call_mc_sums, lambda m: normal_draws(m, SEED)),
            "welford": (price_call_mc_welford, lambda m: normal_draws(m, SEED)),
            "grid": (price_call_mc_sums, grid_draws)}
BS = black_scholes_call(**P)


def timed(f, *a):
    t = perf_counter()
    out = f(*a)
    return perf_counter() - t, out


def run_benchmark():
    for f, draws in VERSIONS.values():  # warm-up
        f(**P, draws=list(draws(1000)))
    rows = []
    for m in (10**3, 10**4, 10**5, 10**6):
        for name, (f, draws) in VERSIONS.items():
            for rep in range(1, REPEATS + 1):
                t_draws, z = timed(lambda: list(draws(m)))   # draws only
                t_est, (est, se) = timed(lambda: f(**P, draws=z))         # estimation on the list
                t_tot, (est2, se2) = timed(lambda: f(**P, draws=draws(m)))  # streamed
                assert (est, se) == (est2, se2)  # same draws -> same numbers
                seed = "" if name == "grid" else SEED  # a grid has no seed
                rows += [(name, m, seed, rep, "draws", t_draws, "", ""),
                         (name, m, seed, rep, "estimate", t_est, est, se),
                         (name, m, seed, rep, "total", t_tot, est2, se2)]
    with open("results.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow("version m seed repeat phase seconds estimate standard_error".split())
        w.writerows(rows)
    print(f"{'version':8}{'m':>9}{'draws':>10}{'estimate':>10}{'total':>10}   (median s)   C_hat   SE  |err|  sqrt(m)*SE")
    for name in VERSIONS:
        for m in (10**3, 10**4, 10**5, 10**6):
            med = {ph: statistics.median(r[5] for r in rows if r[:2] == (name, m) and r[4] == ph)
                   for ph in ("draws", "estimate", "total")}
            est, se = next(r[6:] for r in rows if r[:2] == (name, m) and r[4] == "estimate")
            print(f"{name:8}{m:9}{med['draws']:10.4f}{med['estimate']:10.4f}{med['total']:10.4f}"
                  f"   {est:.4f} {se:.4f} {abs(est - BS):.5f} {sqrt(m) * se:.2f}")


def grid_vs_random():
    errs = ([], [])
    print(f"\n{'m':>7} | {'grid |err|':>10} {'SE':>8} {'sqrt(m)SE':>9} | {'rand |err|':>10} {'SE':>8} {'sqrt(m)SE':>9}")
    for m in (10, 100, 10**3, 10**4, 10**5):
        cells = []
        for k, z in enumerate((grid_draws(m), normal_draws(m, SEED))):
            est, se = price_call_mc_sums(**P, draws=z)
            errs[k].append(abs(est - BS))
            cells.append(f"{abs(est - BS):10.5f} {se:8.5f} {sqrt(m) * se:9.3f}")
        print(f"{m:7} | {cells[0]} | {cells[1]}")
    for label, e in zip(("grid", "random"), errs):  # slope of log|err| against log m, m = 10..1e5
        print(f"log-log slope {label}: {(log(e[-1]) - log(e[0])) / (log(1e5) - log(10)):.2f}")


def memory():
    m = 10**6
    print()
    for label, make in (("generator", lambda: normal_draws(m, SEED)), ("list", lambda: list(normal_draws(m, SEED)))):
        tracemalloc.start()
        price_call_mc_sums(**P, draws=make())
        peak = tracemalloc.get_traced_memory()[1]
        tracemalloc.stop()
        print(f"tracemalloc peak, m=1e6, {label}: {peak / 1e6:.2f} MB")


if __name__ == "__main__":
    print(f"Python {sys.version.split()[0]}, {platform.platform()}, {platform.processor() or platform.machine()}")
    run_benchmark()
    grid_vs_random()
    memory()
