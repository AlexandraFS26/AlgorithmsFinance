# Class 6 lab: PriceCallMC on synthetic draws

Standard library only (CPython 3.13.15, macOS 26.5.1, Apple M4 Pro). From this folder:

```bash
python3 -m unittest -v    # 14 tests, < 0.2 s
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
* Phases: `draws` = `list(generator)`, `estimation` = pricer on that list (the same list for sums and Welford),
  and `total` = pricer fed by the generator directly (measured, not summed).

**What changed in the revision, and why:**
* `s2 - m C^2` cancels catastrophically.
  * With seven equal draws it is -3.6e-15. Without the `max(., 0)` guard this gave a math domain error (first draft).
  * With 20, 30 or 100 equal draws it is positive, so the sums version reports SE ≈ 8e-9 instead of 0.
* Welford's update works with deviations from the running mean, so equal draws give M = 0 exactly.
* Cost: one division per draw. Estimation takes 6.5e-8 s per path instead of 4.6e-8 s per path at m = 10^6.

## Results (benchmark.py, one run; times are medians of 3 repeats)

`rate` = log10(error at m/10 / error at m), measured against the exact Black-Scholes value; it is the slope per decade of m.

| version | m | estimate | SE | abs(C - 9.9251) | abs(C - BS) | rate | sqrt(m) SE | draws s | estimation s | total s | total s/path |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| sums | 10 | 6.519142 | 3.140379 | 3.41e+00 | 3.41e+00 |  | 9.931 | 6.38e-06 | 1.63e-06 | 6.75e-06 | 6.75e-07 |
| sums | 100 | 9.904145 | 1.573540 | 2.10e-02 | 2.09e-02 | 2.21 | 15.735 | 1.30e-05 | 4.46e-06 | 1.70e-05 | 1.70e-07 |
| sums | 1,000 | 10.634349 | 0.489917 | 7.09e-01 | 7.09e-01 | -1.53 | 15.493 | 9.42e-05 | 4.23e-05 | 1.52e-04 | 1.52e-07 |
| sums | 10,000 | 9.909393 | 0.144142 | 1.57e-02 | 1.57e-02 | 1.66 | 14.414 | 8.44e-04 | 4.40e-04 | 1.27e-03 | 1.27e-07 |
| sums | 100,000 | 9.951490 | 0.045677 | 2.64e-02 | 2.64e-02 | -0.23 | 14.444 | 8.44e-03 | 4.70e-03 | 1.35e-02 | 1.35e-07 |
| sums | 1,000,000 | 9.914383 | 0.014402 | 1.07e-02 | 1.07e-02 | 0.39 | 14.402 | 8.69e-02 | 4.57e-02 | 1.32e-01 | 1.32e-07 |
| Welford | 10 | 6.519142 | 3.140379 | 3.41e+00 | 3.41e+00 |  | 9.931 | 6.04e-06 | 1.12e-06 | 6.87e-06 | 6.87e-07 |
| Welford | 100 | 9.904145 | 1.573540 | 2.10e-02 | 2.09e-02 | 2.21 | 15.735 | 1.76e-05 | 6.21e-06 | 1.97e-05 | 1.97e-07 |
| Welford | 1,000 | 10.634349 | 0.489917 | 7.09e-01 | 7.09e-01 | -1.53 | 15.493 | 1.00e-04 | 7.00e-05 | 1.54e-04 | 1.54e-07 |
| Welford | 10,000 | 9.909393 | 0.144142 | 1.57e-02 | 1.57e-02 | 1.66 | 14.414 | 8.25e-04 | 6.57e-04 | 1.61e-03 | 1.61e-07 |
| Welford | 100,000 | 9.951490 | 0.045677 | 2.64e-02 | 2.64e-02 | -0.23 | 14.444 | 8.53e-03 | 6.74e-03 | 1.61e-02 | 1.61e-07 |
| Welford | 1,000,000 | 9.914383 | 0.014402 | 1.07e-02 | 1.07e-02 | 0.39 | 14.402 | 8.73e-02 | 6.47e-02 | 1.60e-01 | 1.60e-07 |
| grid | 10 | 9.496763 | 4.325431 | 4.28e-01 | 4.28e-01 |  | 13.678 | 1.00e-06 | 1.00e-06 | 1.87e-06 | 1.87e-07 |
| grid | 100 | 9.887643 | 1.429446 | 3.75e-02 | 3.74e-02 | 1.06 | 14.294 | 7.67e-06 | 8.04e-06 | 1.39e-05 | 1.39e-07 |
| grid | 1,000 | 9.921436 | 0.455394 | 3.66e-03 | 3.62e-03 | 1.01 | 14.401 | 8.63e-05 | 5.61e-05 | 1.41e-04 | 1.41e-07 |
| grid | 10,000 | 9.924697 | 0.144162 | 4.03e-04 | 3.56e-04 | 1.01 | 14.416 | 7.94e-04 | 6.02e-04 | 1.57e-03 | 1.57e-07 |
| grid | 100,000 | 9.925018 | 0.045594 | 8.18e-05 | 3.55e-05 | 1.00 | 14.418 | 7.94e-03 | 6.15e-03 | 1.51e-02 | 1.51e-07 |
| grid | 1,000,000 | 9.925050 | 0.014418 | 4.99e-05 | 3.57e-06 | 1.00 | 14.418 | 8.25e-02 | 6.17e-02 | 1.51e-01 | 1.51e-07 |

* **Runtime is Θ(m).** For m ≥ 10^3, total seconds per path stay within 1.3-1.5e-7 (sums), 1.5-1.6e-7 (Welford) and 1.4-1.6e-7 (grid).
  At m = 10^6, 54-66 % of the total is spent generating the draws (`inv_cdf`).
* **√m · SE settles at 14.40**, which is σ_Y.
* **Memory at m = 10^6:** 3.5 KB peak when the draws are streamed, against 32.5 MB when stored as a list
  (about 32 bytes per draw: a float object and a list slot).

## Grid questions

1. **The grid error falls faster.**
   * Grid: the error against the exact price falls tenfold per decade (rate 1.00), so it is O(1/m).
     From 0.43 at m = 10 to 3.6e-5 at m = 10^5.
   * Random draws: the error jumps around (3.4, 0.021, 0.71, 0.016, 0.026), because it is a single draw of a noise term.
     Its scale is the SE, which falls by √10 per decade, so it is O(m^-1/2).
   * Caveat: 9.9251 is rounded (the exact value is 9.925054). Against 9.9251 the grid error seems to stall at large m
     (8.2e-5 at 10^5, 5.0e-5 at 10^6), so the rate must be estimated against `black_scholes_call`.
2. **The reported SE is no longer meaningful.**
   * The formula assumes independent draws. The grid is deterministic and evenly spread, so the SE (0.046 at m = 10^5)
     only measures the spread of payoffs across the grid. The actual error is 3.6e-5, about 1,300 times smaller.
   * A seed means nothing now: every seed gives the same points and the same estimate.
   * The coverage test would give 200 identical intervals that all contain 9.9251 (e.g. m = 1,000: error 0.004,
     half-width 0.89), so 200/200. That is outside 184-196: the 95 % statement no longer holds.
3. **12 dimensions:**
   * A grid with 10 values per dimension needs 10^12 points.
   * With m points in d dimensions, a product grid has m^(1/d) points per axis. At the 1-D rate seen here, its error
     falls like m^(-1/d) (m^(-1/12) for a monthly path). Monte Carlo keeps m^(-1/2) in any dimension.
   * So a grid beats random draws only in very low dimension (d = 1 here).
   * Quasi-Monte Carlo keeps the even spread without the product structure. Low-discrepancy sequences (Sobol, Halton)
     reach errors near (log m)^d / m for any m. Randomised QMC (random shifts or scrambling) brings back a meaningful seed,
     standard error and coverage.

## Unfinished parts

None. The optional `tracemalloc` measurement was done for the revised pricer only.

## AI record

Claude (Anthropic, in Claude Code) read the slides, checked them for traps and drafted the code, tests, benchmark and this README.
I approved the plan before any code was written. I asked for minimal code without AI slop, with speed of the code as a priority.

* **Accepted:**
  * `unittest` (pytest is not in the standard library).
  * Divisor m - 1, checked against the trace.
  * The `max(., 0)` guard in the sums version.
  * The speed choices above.
  * Tolerances of 4 standard errors for the draw statistics.
  * Testing the u = 0 redraw with `unittest.mock`.
  * Rates measured against the exact Black-Scholes value.
  * One CSV covering both the grid study and the benchmark.
* **Corrected:**
  * The first sums draft had no guard, and the seven-draw test failed with a math domain error, as the slides predicted.
  * The first payoff was a closure called once per draw. It was replaced by inline code before any measurement.
  * The benchmark summary read a leftover loop variable. It was replaced by a constant, and the benchmark was rerun.
* **Rejected:**
  * Weakening `SE == 0` for the sums version. The new 30-draw case tests Welford only.
  * Checks on r, types or NaN, because the slides say "nothing more".
  * numpy/matplotlib (ratios are used instead of a log-log plot).
  * Building a payoff list for `sum(map(...))`, because it would store all m payoffs and lose streaming.
  * Assignment-1 extras (dashboard, provenance, command-line options).
* **Check:** the lab PDF contains no hidden text (its text streams match the visible slides).
