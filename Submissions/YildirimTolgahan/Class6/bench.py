"""Runtime, accuracy and grid comparison. Writes results.csv; prints a summary."""
import csv
import time
import tracemalloc
from math import sqrt
from statistics import median

import mc

P = (100, 100, 0.04, 0.2, 1)
BS = mc.black_scholes_call(*P)
PRICERS = {"sums": mc.price_call_mc_sums, "welford": mc.price_call_mc}
rows = []      # version, m, seed, repeat, phase, seconds, estimate, standard_error


def timed(f, *args):
    start = time.perf_counter()
    out = f(*args)
    return time.perf_counter() - start, out


def draw_list(m):
    return list(mc.normal_draws(m, 42))


for f in PRICERS.values():                                  # warm-up
    f(*P, draw_list(1000))
for m in (10**3, 10**4, 10**5, 10**6):
    for repeat in (1, 2, 3):
        t_draws, z = timed(draw_list, m)
        for name, f in PRICERS.items():                     # both versions price the same list
            t_est, (est, se) = timed(f, *P, z)
            for phase, seconds in (("draws", t_draws), ("estimate", t_est), ("total", t_draws + t_est)):
                rows.append((name, m, 42, repeat, phase, seconds, est, se))
compare = []
for m in (10, 10**2, 10**3, 10**4, 10**5):                  # grid against random, same pricer
    t, grid = timed(mc.price_call_mc, *P, mc.grid_draws(m))
    rows.append(("grid", m, "", 1, "total", t, *grid))
    t, rand = timed(mc.price_call_mc, *P, mc.normal_draws(m, 42))
    rows.append(("welford", m, 42, 1, "streamed", t, *rand))
    compare.append((m, grid, rand))

with open("results.csv", "w", newline="") as handle:        # after all timing
    writer = csv.writer(handle)
    writer.writerow(["version", "m", "seed", "repeat", "phase", "seconds", "estimate", "standard_error"])
    writer.writerows(rows)

print("median seconds (seconds per path)")
for name in PRICERS:
    for m in (10**3, 10**4, 10**5, 10**6):
        cells = []
        for phase in ("draws", "estimate", "total"):
            s = median(r[5] for r in rows if r[:2] == (name, m) and r[4] == phase)
            cells.append(f"{phase} {s:.4f} ({s / m:.2e})")
        print(f"{name:8s} m={m:<8d}", "  ".join(cells))
print("\naccuracy, random draws, seed 42")
for r in rows:
    if r[0] == "welford" and r[3] == 1 and r[4] == "total":
        m, est, se = r[1], r[6], r[7]
        print(f"m={m:<8d} estimate {est:.5f}  se {se:.6f}  |err 9.9251| {abs(est - 9.9251):.5f}  "
              f"|err BS| {abs(est - BS):.5f}  sqrt(m)*se {sqrt(m) * se:.3f}")
print("\ngrid against random: |error to Black-Scholes|, reported standard error")
for m, grid, rand in compare:
    print(f"m={m:<7d} grid {abs(grid[0] - BS):.3e} (|err 9.9251| {abs(grid[0] - 9.9251):.3e}, se {grid[1]:.4f})"
          f"   random {abs(rand[0] - BS):.3e} (se {rand[1]:.4f})")

tracemalloc.start()                                         # last: never inside a timed run
mc.price_call_mc(*P, mc.normal_draws(10**6, 42))
streamed = tracemalloc.get_traced_memory()[1]
tracemalloc.reset_peak()
mc.price_call_mc(*P, draw_list(10**6))
print(f"\npeak traced bytes at m=1e6: streamed {streamed:,}, stored {tracemalloc.get_traced_memory()[1]:,}")
