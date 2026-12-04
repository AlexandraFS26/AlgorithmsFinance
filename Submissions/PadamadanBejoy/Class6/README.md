# Class 6 Lab: PriceCallMC — PadamadanBejoy

Run tests: `python3 -m unittest -v` (from this folder).
Run benchmark: `python3 benchmark.py` (writes `results.csv`, prints a summary).

## Revision (sums → Welford)
Running sums compute the variance as s2 − m·C², a difference of two large, nearly equal numbers,
so rounding can make it slightly negative (seven Z = 0 draws). The sums version clips it at 0.
Welford updates deviations from the running mean, so M ≥ 0 by construction and no clipping is needed.
Both versions pass the same, unchanged tests.

## Grid questions
- Error vs m (seed 42 for random): grid |error| falls ~10× per 10× m (0.43, 0.037, 0.0036, 0.00036, 0.000036),
  rate ≈ 1/m. Random |error| falls ≈ 1/√m and is noisy (e.g. 0.71 at 10^3, 0.011 at 10^6). The grid error falls faster.
- The reported standard error is no longer meaningful for the grid: it measures the spread of payoffs
  (√m·SE ≈ 14.4 for both), not the estimation error, which is ~1000× smaller at m = 10^5.
- A seed means nothing for the grid: the draws are deterministic, so every "seed" gives the same estimate.
  The coverage test would give 200 of 200 (the same over-wide interval every time), not ~190.
- A monthly path needs 12 draws: a grid with 10 values per dimension needs 10^12 points.
  Grid cost grows as k^d, while the Monte Carlo rate 1/√m does not depend on dimension, so grids only win
  in very low dimensions. Quasi-Monte Carlo (e.g. Sobol) spreads points evenly without a full grid,
  with error roughly (log m)^d / m.

## Benchmark
Draw generation and estimation timed separately with perf_counter, warm-up, 3 repeats, median reported.
Seconds per path ≈ 1e-7 for every m, so cost is Θ(m). √m·SE settles near 14.4.
Raw data: `results.csv`. Not done: tracemalloc memory comparison (optional).

## AI record
Used Claude for explanations, the test file, pricer, and benchmark drafts. Accepted: ...
Corrected/rejected: ... (fill in honestly)
## AI record
Used Claude (Anthropic) throughout the lab.
- Accepted: explanations of the task, test file, pricer (sums and Welford), benchmark script, README draft.
- Checked: ran all tests myself (8/8 pass) and the benchmark on my machine; numbers in this README are from my run.
- Corrected/rejected: <write anything you changed, or "nothing rejected">.