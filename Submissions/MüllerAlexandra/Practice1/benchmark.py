"""Runtime of both estimators on normal and duplicate-heavy losses. Writes results.csv.

Run: py benchmark.py   (prints the median table after all timing is done)
Rules: time.perf_counter; per (dataset, version, m) one unrecorded warm-up, then three
recorded repeats of each phase. "generate" times only building the loss list;
"estimate" times only the estimator on a list built before timing, the same list for
v1 and v2. alpha = 0.8 (the task's running-case alpha; the task does not fix one).
"""

import csv
import statistics
import time

from practice1 import duplicate_losses, estimate_var_es_v1, estimate_var_es_v2, synthetic_losses

SIZES = (1_000, 10_000, 100_000, 1_000_000)
SEED, REPEATS, ALPHA = 42, 3, 0.8
DATASETS = {"normal": synthetic_losses, "duplicates": duplicate_losses}
VERSIONS = {"v1": estimate_var_es_v1, "v2": estimate_var_es_v2}
HEADER = ["dataset", "version", "m", "seed", "repeat", "phase", "seconds", "var", "es"]


def timed(f):
    t0 = time.perf_counter()
    out = f()
    return time.perf_counter() - t0, out


def main():
    rows = []
    for dataset, gen in DATASETS.items():
        for m in SIZES:
            losses = gen(m, SEED)                  # built once, outside timing
            for version, estimate in VERSIONS.items():
                phases = {
                    "generate": lambda: gen(m, SEED),
                    "estimate": lambda: estimate(losses, ALPHA, SEED),
                }
                for phase, f in phases.items():
                    f()                            # unrecorded warm-up
                    for rep in range(1, REPEATS + 1):
                        sec, out = timed(f)
                        var, es = out if phase == "estimate" else ("", "")
                        rows.append([dataset, version, m, SEED, rep, phase, sec, var, es])
    with open("results.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(HEADER)
        w.writerows(rows)

    print("| dataset | m | v1 estimate s | v2 estimate s | v2/v1 | generate s | VaR | ES | agree |")
    print("|---|---|---|---|---|---|---|---|---|")
    for dataset in DATASETS:
        for m in SIZES:
            sel = [r for r in rows if r[0] == dataset and r[2] == m]
            med = {v: statistics.median(r[6] for r in sel if r[1] == v and r[5] == "estimate")
                   for v in VERSIONS}
            gen_med = statistics.median(r[6] for r in sel if r[5] == "generate")
            pairs = {(r[7], r[8]) for r in sel if r[5] == "estimate"}
            var, es = next(iter(pairs))
            print(f"| {dataset} | {m:,} | {med['v1']:.4f} | {med['v2']:.4f} | "
                  f"{med['v2'] / med['v1']:.2f} | {gen_med:.4f} | {var:.6g} | {es:.6g} | "
                  f"{'yes' if len(pairs) == 1 else 'NO'} |")


if __name__ == "__main__":
    main()
