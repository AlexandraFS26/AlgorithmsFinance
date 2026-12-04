import csv
import tracemalloc
from math import sqrt
from statistics import median
from time import perf_counter

from mc import normal_draws, grid_draws, price_call_mc_sums, price_call_mc_welford

CASE = dict(S0=100.0, K=100.0, r=0.04, sigma=0.2, T=1.0)
BS = 9.9251
SEED = 42
VERSIONS = {  # name: (draw generator, pricer)
    "sums": (lambda m: normal_draws(m, SEED), price_call_mc_sums),
    "welford": (lambda m: normal_draws(m, SEED), price_call_mc_welford),
    "grid": (grid_draws, price_call_mc_welford),
}


def run(make, price, m):
    t0 = perf_counter()
    draws = list(make(m))  # stored first, so estimation is timed on its own
    t1 = perf_counter()
    c, se = price(**CASE, draws=draws)
    t2 = perf_counter()
    return t1 - t0, t2 - t1, c, se


rows = []
for name, (make, price) in VERSIONS.items():
    for m in (10**3, 10**4, 10**5, 10**6):
        run(make, price, m)  # warm-up, not recorded
        for rep in (1, 2, 3):
            t_draw, t_est, c, se = run(make, price, m)
            seed = "" if name == "grid" else SEED
            rows.append([name, m, seed, rep, "draws", t_draw, "", ""])
            rows.append([name, m, seed, rep, "estimate", t_est, c, se])
            rows.append([name, m, seed, rep, "total", t_draw + t_est, c, se])

with open("results.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["version", "m", "seed", "repeat", "phase", "seconds", "estimate", "standard_error"])
    w.writerows(rows)

print("version   m        draws_s  est_s    total_s  us/path  estimate  se       |err|     sqrt(m)*se")
for name in VERSIONS:
    for m in (10**3, 10**4, 10**5, 10**6):
        med = {p: median(r[5] for r in rows if r[0] == name and r[1] == m and r[4] == p)
               for p in ("draws", "estimate", "total")}
        c, se = next(r[6:8] for r in rows if r[0] == name and r[1] == m and r[4] == "estimate")
        print(f"{name:9} {m:<8} {med['draws']:.4f}   {med['estimate']:.4f}   {med['total']:.4f}   "
              f"{med['total'] / m * 1e6:.2f}     {c:.4f}    {se:.4f}   {abs(c - BS):.2e}  {sqrt(m) * se:.2f}")

# peak memory at m = 1e6: draws streamed from a generator vs stored in a list
for label, make_draws in (("streamed", lambda: normal_draws(10**6, SEED)),
                          ("stored", lambda: list(normal_draws(10**6, SEED)))):
    tracemalloc.start()
    price_call_mc_welford(**CASE, draws=make_draws())
    peak = tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()
    print(f"peak memory, {label}: {peak:,} bytes")
