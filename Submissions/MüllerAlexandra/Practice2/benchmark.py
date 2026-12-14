"""Runtime of both sorters on normal and duplicate-heavy data. Writes results.csv.

Run: py benchmark.py   (v1 on duplicates is Theta(m^2), so m = 10^5 takes the longest)
Seed 42 for data and pivots. Per (dataset, m) one list is generated outside timing and the
same list is sorted by v1 and v2; one unrecorded warm-up, then 3 recorded repeats with the
versions alternating. `generate` times only synthetic_values, `sort` only the sorter.
"""

import csv
import statistics
import time

from practice2 import randomized_quicksort_v1, randomized_quicksort_v2, synthetic_values

SIZES = (1_000, 10_000, 100_000, 1_000_000)
SEED, REPEATS = 42, 3
DATASETS = {"normal": False, "duplicates": True}
VERSIONS = {"v1": randomized_quicksort_v1, "v2": randomized_quicksort_v2}
# v1 on 5 values makes about m^2/10 comparisons: 1e11 at m = 1e6 (hours per sort), not run.
SKIP = {("duplicates", "v1", 1_000_000)}


def timed(f):
    t0 = time.perf_counter()
    out = f()
    return time.perf_counter() - t0, out


def main():
    rows = []
    for dataset, dup in DATASETS.items():
        for m in SIZES:
            data = synthetic_values(m, SEED, dup)
            versions = {n: f for n, f in VERSIONS.items() if (dataset, n, m) not in SKIP}
            outputs = {}
            for name, sort in versions.items():            # unrecorded warm-up
                synthetic_values(m, SEED, dup)
                outputs[name] = sort(data, SEED)[0]
            if len(outputs) == 2:
                print(f"{dataset} m={m}: v1 and v2 sorted lists identical: {outputs['v1'] == outputs['v2']}")
            for rep in range(1, REPEATS + 1):
                for name, sort in versions.items():
                    sec, _ = timed(lambda: synthetic_values(m, SEED, dup))
                    rows.append([dataset, name, m, SEED, rep, "generate", sec, ""])
                    sec, (_, c) = timed(lambda: sort(data, SEED))
                    rows.append([dataset, name, m, SEED, rep, "sort", sec, c])

    with open("results.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["dataset", "version", "m", "seed", "repeat", "phase", "seconds", "comparisons"])
        w.writerows(rows)

    print("| dataset | m | version | median sort s | comparisons |")
    print("|---|---|---|---|---|")
    for dataset in DATASETS:
        for m in SIZES:
            for name in VERSIONS:
                sort_rows = [r for r in rows if r[:3] == [dataset, name, m] and r[5] == "sort"]
                if sort_rows:
                    med = statistics.median(r[6] for r in sort_rows)
                    counts = {r[7] for r in sort_rows}
                    print(f"| {dataset} | {m:,} | {name} | {med:.4f} | {', '.join(f'{c:,}' for c in counts)} |")
                else:
                    print(f"| {dataset} | {m:,} | {name} | not run | |")


if __name__ == "__main__":
    main()
