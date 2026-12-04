"""python3 benchmark.py: writes results.csv and memory.csv, then prints the summary tables."""
import csv
import math
import time
import tracemalloc
from pathlib import Path
from statistics import linear_regression, median

from mc import black_scholes_call, grid_draws, normal_draws, price_call_mc, price_call_mc_sums

CASE = (100.0, 100.0, 0.04, 0.2, 1.0)
SEED = 42
VERSIONS = {
    "sums": (price_call_mc_sums, lambda m: normal_draws(m, SEED)),
    "Welford": (price_call_mc, lambda m: normal_draws(m, SEED)),
    "grid": (price_call_mc, grid_draws),
}
MS = [10**k for k in range(1, 7)]  # grid study uses 10..1e5, runtime benchmark 1e3..1e6
PHASES = ("draws", "estimation", "total")
HERE = Path(__file__).parent

rows = []
for m in MS:
    for version, (price, gen) in VERSIONS.items():
        draws = list(gen(m))  # identical draws for sums and Welford: same seed
        runs = (
            lambda: list(gen(m)),
            lambda: price(*CASE, draws),
            lambda: price(*CASE, gen(m)),  # total: draws streamed into the pricer
        )
        for phase, run in zip(PHASES, runs):
            run()  # warm-up
            for repeat in (1, 2, 3):
                out = None  # free the previous result outside the timed window
                t0 = time.perf_counter()
                out = run()
                seconds = time.perf_counter() - t0
                est, se = ("", "") if phase == "draws" else out
                rows.append([version, m, "" if version == "grid" else SEED, repeat, phase, seconds, est, se])

memory = []
for kind, make in (("streamed", lambda: normal_draws(10**6, SEED)), ("stored", lambda: list(normal_draws(10**6, SEED)))):
    tracemalloc.start()
    price_call_mc(*CASE, make())
    memory.append(["Welford", 10**6, SEED, kind, tracemalloc.get_traced_memory()[1]])
    tracemalloc.stop()

with open(HERE / "results.csv", "w", newline="") as f:
    csv.writer(f).writerows([["version", "m", "seed", "repeat", "phase", "seconds", "estimate", "standard_error"], *rows])
with open(HERE / "memory.csv", "w", newline="") as f:
    csv.writer(f).writerows([["version", "m", "seed", "input", "peak_traced_bytes"], *memory])

bs = black_scholes_call(*CASE)
print(f"Black-Scholes {bs:.6f}\n")
print("| version | m | estimate | SE | abs(C - 9.9251) | abs(C - BS) | rate | sqrt(m) SE | draws s | estimation s | total s | total s/path |")
print("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
errors = {}
for version in VERSIONS:
    prev = None
    for m in MS:
        r = [x for x in rows if x[0] == version and x[1] == m]
        med = {p: median(x[5] for x in r if x[4] == p) for p in PHASES}
        est, se = r[-1][6], r[-1][7]
        err = abs(est - bs)
        rate = f"{math.log10(prev / err):.2f}" if prev else ""  # slope of log error per decade of m
        prev = err
        errors.setdefault(version, []).append(err)
        print(f"| {version} | {m:,} | {est:.6f} | {se:.6f} | {abs(est - 9.9251):.2e} | {err:.2e} | {rate} | {math.sqrt(m) * se:.3f} "
              f"| {med['draws']:.2e} | {med['estimation']:.2e} | {med['total']:.2e} | {med['total'] / m:.2e} |")
print()
for version, errs in errors.items():  # least-squares fit over the grid study, m = 10..1e5
    fit = linear_regression([math.log10(m) for m in MS[:5]], [math.log10(e) for e in errs[:5]])
    print(f"{version}: slope of log10 abs(C - BS) on log10 m = {fit.slope:.2f}")
print()
for row in memory:
    print(f"peak traced bytes, m = 1e6, {row[3]}: {row[4]:,}")
