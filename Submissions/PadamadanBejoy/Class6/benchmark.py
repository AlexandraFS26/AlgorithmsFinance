"""Benchmark the pricers and compare random with grid draws; writes results.csv."""
import csv
from math import sqrt
from statistics import median
from time import perf_counter
from pricer import (normal_draws, grid_draws, black_scholes_call,
                    price_call_mc_sums, price_call_mc_welford)

CASE = (100.0, 100.0, 0.04, 0.20, 1.0)
BS = black_scholes_call(*CASE)
SEED = 42
REPEATS = 3
VERSIONS = {"sums": price_call_mc_sums, "welford": price_call_mc_welford}

rows = []


def timed(f):
    t = perf_counter()
    out = f()
    return out, perf_counter() - t


def run(version, m, seed, make_draws, price):
    for rep in range(1, REPEATS + 1):
        draws, t_draw = timed(lambda: list(make_draws()))
        (est, se), t_est = timed(lambda: price(*CASE, draws))   # pre-generated list
        for phase, sec in (("draws", t_draw), ("estimate", t_est), ("total", t_draw + t_est)):
            rows.append([version, m, seed, rep, phase, sec, est, se])


# warm up
price_call_mc_sums(*CASE, list(normal_draws(1000, SEED)))

# runtime and accuracy, random draws, both versions
for m in (10**3, 10**4, 10**5, 10**6):
    for name, price in VERSIONS.items():
        run(name, m, SEED, lambda: normal_draws(m, SEED), price)

# grid versus random, m = 10 .. 10^5 (unchanged pricer: Welford)
for m in (10, 10**2, 10**3, 10**4, 10**5):
    run("grid", m, "", lambda: grid_draws(m), price_call_mc_welford)
    if m < 10**3:
        run("welford", m, SEED, lambda: normal_draws(m, SEED), price_call_mc_welford)

with open("results.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["version", "m", "seed", "repeat", "phase", "seconds", "estimate", "standard_error"])
    w.writerows(rows)

# summary: medians over repeats
print(f"{'version':8} {'m':>8} {'est':>9} {'se':>8} {'|err|':>9} {'sqrt(m)*se':>10} {'s/path est':>11}")
for v, m in sorted({(r[0], r[1]) for r in rows}):
    sel = [r for r in rows if r[0] == v and r[1] == m]
    est, se = sel[0][6], sel[0][7]
    t = median(r[5] for r in sel if r[4] == "estimate")
    print(f"{v:8} {m:>8} {est:9.4f} {se:8.4f} {abs(est - BS):9.2e} {sqrt(m) * se:10.2f} {t / m:11.2e}")