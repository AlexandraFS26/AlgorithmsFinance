import csv
import math
import statistics
import time
import tracemalloc

import mc

S0, K, r, sigma, T = 100.0, 100.0, 0.04, 0.2, 1.0
SEED = 42
BS = mc.black_scholes_call(S0, K, r, sigma, T)
PRICERS = {"sums": mc.price_call_mc_sums, "welford": mc.price_call_mc_welford, "grid": mc.price_call_mc_welford}
MS = [10**k for k in range(1, 7)]


def draws(version, m):
    return mc.grid_draws(m) if version == "grid" else mc.normal_draws(m, SEED)


def timed(f, *args):
    t0 = time.perf_counter()
    out = f(*args)
    return time.perf_counter() - t0, out


rows = []
for m in MS:
    for version, price in PRICERS.items():
        seed = "" if version == "grid" else SEED
        price(S0, K, r, sigma, T, list(draws(version, m)))  # warm-up
        for rep in (1, 2, 3):
            t_draws, z = timed(list, draws(version, m))
            t_est, (est, se) = timed(price, S0, K, r, sigma, T, z)
            t_tot, (est_t, se_t) = timed(price, S0, K, r, sigma, T, draws(version, m))
            rows += [(version, m, seed, rep, "draws", t_draws, "", "", ""),
                     (version, m, seed, rep, "estimate", t_est, est, se, ""),
                     (version, m, seed, rep, "total", t_tot, est_t, se_t, "")]

# memory in a separate pass (tracemalloc slows execution): same draws streamed vs stored
m = MS[-1]
for phase in ("peak_stream", "peak_list"):
    tracemalloc.start()
    z = mc.normal_draws(m, SEED) if phase == "peak_stream" else list(mc.normal_draws(m, SEED))
    est, se = mc.price_call_mc_welford(S0, K, r, sigma, T, z)
    peak = tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()
    del z
    rows.append(("welford", m, SEED, 1, phase, "", est, se, peak))

with open("results/results.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["version", "m", "seed", "repeat", "phase", "seconds", "estimate", "standard_error", "peak_bytes"])
    w.writerows(rows)

print(f"Black-Scholes reference {BS:.6f}")
print("version  m        draws_s   estimate_s total_s   us/path  estimate  SE        |err|     sqrt(m)*SE")
err = {}
for version in PRICERS:
    for m in MS:
        med = {p: statistics.median(r[5] for r in rows if r[0] == version and r[1] == m and r[4] == p)
               for p in ("draws", "estimate", "total")}
        est, se = next((r[6], r[7]) for r in rows if r[0] == version and r[1] == m and r[4] == "estimate")
        err[version, m] = abs(est - BS)
        print(f"{version:8} {m:<8} {med['draws']:.6f}  {med['estimate']:.6f}   {med['total']:.6f}  "
              f"{1e6 * med['total'] / m:7.3f}  {est:.6f}  {se:.6f}  {err[version, m]:.2e}  {math.sqrt(m) * se:.3f}")
print("error rate per decade of m, -log10(err(10m)/err(m)):")
for version in ("welford", "grid"):
    print(version, " ".join(f"{-math.log10(err[version, 10 * m] / err[version, m]):.2f}" for m in MS[:-1]),
          f"| overall 10..1e6: {-math.log10(err[version, MS[-1]] / err[version, MS[0]]) / (len(MS) - 1):.2f}")
for r in rows[-2:]:
    print(f"{r[4]} m={r[1]}: {r[8]} bytes")
