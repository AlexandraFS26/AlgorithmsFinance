"""Compare seed-42 random draws with a midpoint grid using one unchanged pricer."""

import csv
from pathlib import Path

from draws import grid_draws, normal_draws
from pricing import black_scholes_call, price_call_mc_welford


def main():
    case = dict(S0=100, K=100, r=0.04, sigma=0.20, T=1)
    reference = black_scholes_call(**case)
    rows = []
    for m in (10, 100, 1_000, 10_000, 100_000):
        for kind in ("random", "grid"):
            draws = normal_draws(m, seed=42) if kind == "random" else grid_draws(m)
            estimate, standard_error = price_call_mc_welford(**case, draws=draws)
            rows.append(dict(
                draw_type=kind, m=m, seed=42 if kind == "random" else "",
                estimate=estimate, reported_standard_error=standard_error,
                absolute_error_lab=abs(estimate - 9.9251),
                absolute_error_bs=abs(estimate - reference),
            ))

    output = Path(__file__).resolve().parent / "data" / "grid_comparison.csv"
    with output.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print("Absolute errors against the lab reference 9.9251:")
    print("m          random        grid")
    for random_row, grid_row in zip(rows[::2], rows[1::2]):
        print(f"{random_row['m']:<10} {random_row['absolute_error_lab']:<13.6g}"
              f" {grid_row['absolute_error_lab']:.6g}")
    print(f"Saved {output}")
    print("Grid standard errors are descriptive outputs, not Monte Carlo error bars.")


if __name__ == "__main__":
    main()
