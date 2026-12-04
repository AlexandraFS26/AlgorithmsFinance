# Class 6 lab: PriceCallMC on synthetic draws

Standard library only (CPython 3.13.15, macOS 26.5.1, Apple M4 Pro). From this folder:

```bash
python3 -m unittest -v    # 15 tests, < 0.2 s
python3 benchmark.py      # about 6 s; writes results.csv and memory.csv, prints the table below
```

| File | Content |
|---|---|
| `mc.py` | `normal_draws`, `grid_draws`, `black_scholes_call`, `price_call_mc_sums` (first version), `price_call_mc` (revised: Welford) |
| `test_mc.py` | Tests written first (commit `dbd3076`, failing run in `tests_before_implementation.txt`); later only appended (`TestAddedAfterRevision`) |
| `benchmark.py` | Timing and accuracy, seed 42, warm-up + 3 repeats, `time.perf_counter`; peak memory with `tracemalloc` |
| `results.csv` | Raw results: version, m, seed, repeat, phase, seconds, estimate, standard_error (grid has no seed) |
| `memory.csv` | Peak traced bytes at m = 10^6, draws streamed (generator) and stored (list) |

## Implementation notes

* Standard error = sample standard deviation (divisor m - 1) of the discounted payoff / sqrt(m).
  Only this reproduces the trace (6.9217); divisor m gives 6.1910.
* For speed, the payoff is computed inline as `a * exp(vol * z) - K`, with `exp` bound locally.
  The discount factor is applied once at the end, because mean and standard deviation scale with it.
  The sums version skips zero payoffs.
* `m` is counted while iterating, so generators work. The m < 2 check comes after the loop.
  As specified, only S0, K, sigma, T > 0 and m >= 2 are checked; r is not.
* Phases:
  * `draws` = `list(generator)`.
  * `estimation` = pricer on that list (identical draws for sums and Welford).
  * `total` = pricer fed by the generator directly (measured, not summed).
  * The previous result is freed outside the timed window.

**What changed and why:**
* `s2 - m C^2` loses precision through cancellation.
  * With 7 equal draws it is -3.6e-15, which needs the `max(., 0)` guard.
  * With 30 equal draws it is positive, so the sums version reports SE 9.5e-9 instead of 0.
* Welford accumulates deviations from the running mean, so equal draws give exactly 0.
* Its estimation is slower: 6.4e-8 against 4.4e-8 s per path. It updates on every draw, while the sums version skips the 46 % zero payoffs.

## Results (benchmark.py, one run; times are medians of 3 repeats)

`rate` = log10(error at m/10 / error at m) against the exact Black-Scholes value, i.e. the slope per decade of m.

| version | m | estimate | SE | abs(C - 9.9251) | abs(C - BS) | rate | sqrt(m) SE | draws s | estimation s | total s | total s/path |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| sums | 10 | 6.519142 | 3.140379 | 3.41e+00 | 3.41e+00 |  | 9.931 | 6.96e-06 | 1.71e-06 | 7.33e-06 | 7.33e-07 |
| sums | 100 | 9.904145 | 1.573540 | 2.10e-02 | 2.09e-02 | 2.21 | 15.735 | 1.42e-05 | 4.79e-06 | 1.86e-05 | 1.86e-07 |
| sums | 1,000 | 10.634349 | 0.489917 | 7.09e-01 | 7.09e-01 | -1.53 | 15.493 | 9.18e-05 | 4.53e-05 | 1.39e-04 | 1.39e-07 |
| sums | 10,000 | 9.909393 | 0.144142 | 1.57e-02 | 1.57e-02 | 1.66 | 14.414 | 8.63e-04 | 5.13e-04 | 1.31e-03 | 1.31e-07 |
| sums | 100,000 | 9.951490 | 0.045677 | 2.64e-02 | 2.64e-02 | -0.23 | 14.444 | 8.08e-03 | 4.48e-03 | 1.35e-02 | 1.35e-07 |
| sums | 1,000,000 | 9.914383 | 0.014402 | 1.07e-02 | 1.07e-02 | 0.39 | 14.402 | 8.08e-02 | 4.43e-02 | 1.33e-01 | 1.33e-07 |
| Welford | 10 | 6.519142 | 3.140379 | 3.41e+00 | 3.41e+00 |  | 9.931 | 6.50e-06 | 1.25e-06 | 7.54e-06 | 7.54e-07 |
| Welford | 100 | 9.904145 | 1.573540 | 2.10e-02 | 2.09e-02 | 2.21 | 15.735 | 1.42e-05 | 6.54e-06 | 2.12e-05 | 2.12e-07 |
| Welford | 1,000 | 10.634349 | 0.489917 | 7.09e-01 | 7.09e-01 | -1.53 | 15.493 | 8.87e-05 | 6.29e-05 | 1.67e-04 | 1.67e-07 |
| Welford | 10,000 | 9.909393 | 0.144142 | 1.57e-02 | 1.57e-02 | 1.66 | 14.414 | 7.99e-04 | 6.41e-04 | 1.54e-03 | 1.54e-07 |
| Welford | 100,000 | 9.951490 | 0.045677 | 2.64e-02 | 2.64e-02 | -0.23 | 14.444 | 8.07e-03 | 6.66e-03 | 1.63e-02 | 1.63e-07 |
| Welford | 1,000,000 | 9.914383 | 0.014402 | 1.07e-02 | 1.07e-02 | 0.39 | 14.402 | 8.12e-02 | 6.43e-02 | 1.58e-01 | 1.58e-07 |
| grid | 10 | 9.496763 | 4.325431 | 4.28e-01 | 4.28e-01 |  | 13.678 | 1.04e-06 | 1.12e-06 | 2.04e-06 | 2.04e-07 |
| grid | 100 | 9.887643 | 1.429446 | 3.75e-02 | 3.74e-02 | 1.06 | 14.294 | 7.92e-06 | 6.37e-06 | 1.52e-05 | 1.52e-07 |
| grid | 1,000 | 9.921436 | 0.455394 | 3.66e-03 | 3.62e-03 | 1.01 | 14.401 | 7.90e-05 | 6.98e-05 | 1.64e-04 | 1.64e-07 |
| grid | 10,000 | 9.924697 | 0.144162 | 4.03e-04 | 3.56e-04 | 1.01 | 14.416 | 7.36e-04 | 5.82e-04 | 1.49e-03 | 1.49e-07 |
| grid | 100,000 | 9.925018 | 0.045594 | 8.18e-05 | 3.55e-05 | 1.00 | 14.418 | 7.58e-03 | 6.18e-03 | 1.53e-02 | 1.53e-07 |
| grid | 1,000,000 | 9.925050 | 0.014418 | 4.99e-05 | 3.57e-06 | 1.00 | 14.418 | 7.90e-02 | 6.00e-02 | 1.50e-01 | 1.50e-07 |

* **Runtime is Θ(m).** For m ≥ 10^3, total seconds per path stay within 1.3-1.4e-7 (sums), 1.5-1.7e-7 (Welford) and 1.5-1.6e-7 (grid).
  At m = 10^6, 51-61 % of the total is spent generating the draws.
* **√m · SE settles near σ_Y = 14.42** (exact, closed form): 14.402 with seed 42, 14.418 on the grid.
* **Memory at m = 10^6:** 3.5 KB peak with streamed draws, against 32.5 MB with a stored list (a float object and a list slot per draw).

## Grid questions

1. **The grid error falls faster.**
   * Grid: O(1/m). The per-decade rate is 1.00, and the least-squares slope of log error on log m (m = 10..10^5) is -1.02.
   * Random draws (seed 42): O(m^-1/2). The errors (3.4, 0.021, 0.71, 0.016, 0.026) are noisy, with a fitted slope of -0.43.
     The SE falls by exactly √10 per decade.
   * 9.9251 is rounded (exact 9.925054). Against it, the grid error seems to stall (8.2e-5 at 10^5, 5.0e-5 at 10^6),
     so the rates are measured against `black_scholes_call`.
2. **The reported SE is no longer meaningful.**
   * It assumes independent draws. On the grid it only measures the spread of the payoffs: 0.046 at m = 10^5,
     while the actual error is 3.6e-5, about 1,300 times smaller.
   * A seed means nothing now: every seed gives the same points and the same estimate.
   * The coverage test would give 200 identical intervals that all contain 9.9251 (m = 1,000: error 0.004,
     half-width 0.89). That is 200/200, outside 184-196.
3. **12 dimensions:**
   * 10 values per dimension need 10^12 points.
   * With m points in d dimensions a product grid has m^(1/d) points per axis. At the 1-D rate seen here its error
     falls like m^(-1/d), i.e. m^(-1/12) for a monthly path.
   * Monte Carlo keeps m^(-1/2) in any dimension, so a grid wins only in very low dimension.
   * Quasi-Monte Carlo keeps the even spread without the product structure. Low-discrepancy sequences (Sobol, Halton)
     reach errors near (log m)^d / m for any m. Randomised QMC (random shifts or scrambling) brings back a meaningful seed,
     standard error and coverage.

## Unfinished parts

None. The optional `tracemalloc` measurement was done for the revised pricer only.

## AI record

Claude (Anthropic, in Claude Code) drafted the code, tests, benchmark and this README after I approved its plan.
I asked for minimal code and for speed of the code as a priority. An independent AI review of the finished submission followed.

* **Accepted:**
  * `unittest` (pytest is not in the standard library).
  * Divisor m - 1, checked against the trace.
  * The `max(., 0)` guard.
  * The speed choices above.
  * Tolerances of 4 standard errors for the draw statistics.
  * Testing the u = 0 redraw with `unittest.mock`.
  * Rates measured against the exact Black-Scholes value.
* **Corrected:**
  * The first sums draft had no guard: the seven-draw test failed with a math domain error, as the slides predicted.
  * The first payoff was a closure called per draw. It was replaced by inline code before any measurement.
  * After the review:
    * All required tests use T = 1 and S0 = K, so a missing T or swapped S0, K went unnoticed (7 injected bugs passed).
      I added a test against Hull's value 4.76, which catches all 7.
    * Freeing the previous repeat's result was inside the timed window. It is now outside, and the benchmark was rerun.
    * The Welford slowdown was wrongly attributed to the division alone.
    * σ_Y is 14.42, not 14.40.
* **Rejected:**
  * Weakening `SE == 0` for the sums version. The 30-draw case tests Welford only.
  * Checks on r, types or NaN, because the slides say "nothing more".
  * numpy/matplotlib: slopes come from ratios and `statistics.linear_regression`.
  * A payoff list for `sum(map(...))`, because it would store all m payoffs and lose streaming.
