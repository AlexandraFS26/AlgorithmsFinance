"""Runtime, accuracy and memory of the pricer. Run: python benchmark.py

Writes every repeat to results/raw.csv. Tests, printing and file writing are
outside the timed regions.
"""
import csv
import gc
import platform
import sys
import tracemalloc
from pathlib import Path
from time import perf_counter

from draws import grid_draws, normal_draws
from pricer import price_call_mc, price_call_mc_sums, price_call_mc_welford

CASE = (100.0, 100.0, 0.04, 0.20, 1.0)
SEED = 42
REPEATS = 3
MS = [10, 100, 1_000, 10_000, 100_000, 1_000_000]
VERSIONS = [  # (name, pricer, draw generator)
    ("sums", price_call_mc_sums, lambda m: normal_draws(m, SEED)),
    ("welford", price_call_mc_welford, lambda m: normal_draws(m, SEED)),
    ("skip", price_call_mc, lambda m: normal_draws(m, SEED)),
    ("grid", price_call_mc, grid_draws),
]
OUT = Path(__file__).parent / "results"


def timed(f, *args):
    t0 = perf_counter()
    out = f(*args)
    return perf_counter() - t0, out


def main():
    rows = []
    gc.disable()
    for name, price, make in VERSIONS:
        seed = "" if name == "grid" else SEED
        for m in MS:
            for rep in range(REPEATS + 1):  # repeat 0 is the warm-up, not kept
                t_draws, z = timed(list, make(m))
                t_est, (est, se) = timed(price, *CASE, z)
                t_total, (est_s, se_s) = timed(price, *CASE, make(m))  # streamed
                del z
                if rep == 0:
                    continue
                rows += [
                    (name, m, seed, rep, "draws", t_draws, "", "", ""),
                    (name, m, seed, rep, "estimate", t_est, est, se, ""),
                    (name, m, seed, rep, "total", t_total, est_s, se_s, ""),
                ]
    gc.enable()

    # Peak traced memory at m = 10^6: draws streamed from a generator vs stored in a list.
    m = MS[-1]
    for phase in ("memory_streamed", "memory_stored"):
        tracemalloc.start()
        draws = normal_draws(m, SEED) if phase == "memory_streamed" else list(normal_draws(m, SEED))
        est, se = price_call_mc(*CASE, draws)
        peak = tracemalloc.get_traced_memory()[1]
        tracemalloc.stop()
        del draws
        rows.append(("skip", m, SEED, 1, phase, "", est, se, peak))

    OUT.mkdir(exist_ok=True)
    with open(OUT / "raw.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["version", "m", "seed", "repeat", "phase", "seconds",
                    "estimate", "standard_error", "peak_bytes"])
        w.writerows(rows)
    (OUT / "environment.txt").write_text(
        f"{platform.platform()}, {platform.machine()}, Python {sys.version.split()[0]}\n")
    print(f"wrote {len(rows)} rows to {OUT / 'raw.csv'}")


if __name__ == "__main__":
    main()
