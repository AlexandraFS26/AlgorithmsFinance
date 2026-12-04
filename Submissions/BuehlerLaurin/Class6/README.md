# Class 6 Lab: PriceCallMC on synthetic draws

Files: `mc.py` (random and grid draws, Black–Scholes, pricer version 1 `price_call_mc_sums` and version 2 `price_call_mc_welford` = `price_call_mc`), `tests/test_mc.py`, `bench.py`, `results/results.csv` (raw benchmark), `notes/` (hand trace, decisions, AI log, test runs, benchmark summary). Standard library only.

## How to run (PowerShell, from this folder)

```powershell
python -m unittest -v      # 31 tests, both pricer versions; expected last line: OK
python bench.py            # about 30 s; writes results/results.csv, prints the summary (saved in notes/bench_summary.txt)
```

`python` must be a real Python 3 interpreter; if it is the Microsoft Store placeholder, use `py -3` instead.

## Version 1 → version 2

Version 1 keeps the running sums s and s2 and computes σ̂² = (s2 − mĈ²)/(m − 1): two large, nearly equal numbers are subtracted. With seven draws Z = 0 all payoffs are equal, yet s2 − mĈ² comes out slightly negative (see `notes/TRACE.md`), so version 1 clamps the variance at 0. Version 2 uses Welford's update, which accumulates squared deviations from the running mean: no cancellation, M stays exactly 0 in that case. Both pass the same tests.

## Grid draws: answers (lab slide 5)

Error against the exact Black–Scholes value 9.925054 (the slide value 9.9251 is rounded; the grid error at m = 100000 is already below that rounding). Random draws: seed 42, Welford pricer.

| m | grid abs error | random abs error | random reported SE | grid reported SE |
|---|---|---|---|---|
| 10 | 4.28e-01 | 3.41e+00 | 3.140379 | 4.325431 |
| 100 | 3.74e-02 | 2.09e-02 | 1.573540 | 1.429446 |
| 1000 | 3.62e-03 | 7.09e-01 | 0.489917 | 0.455394 |
| 10000 | 3.56e-04 | 1.57e-02 | 0.144142 | 0.144162 |
| 100000 | 3.55e-05 | 2.64e-02 | 0.045677 | 0.045594 |

1. **Which error falls faster?** The grid. From the ratios per decade of m, the grid error falls by a factor 10 each time (rate 1.00 to 1.06, overall 1.02 for m = 10 to 1000000): about m^-1. The random error falls like m^-1/2 (overall rate 0.50); single ratios are noisy (2.21, -1.53, 1.66, ...) because one seed gives one random error.
2. **Is the reported SE still meaningful?** No. It measures the spread of the payoffs and assumes independent draws; the grid points are fixed, not random. At m = 1000 it reports 0.455394 while the actual error is 3.62e-03. A seed means nothing now: the grid has no randomness, every "seed" gives the same estimate. The coverage test would give the same answer for all 200 seeds: here every interval contains the price (3.62e-03 ≤ 1.96 × 0.455394), so 200 of 200, not about 95 %; the test no longer tests anything.
3. **12 monthly draws:** a full grid with 10 values per dimension needs 10^12 points. The random error σ_Y/√m does not depend on the dimension, while a grid needs exponentially many points to refine every coordinate. A grid only beats random draws in very low dimension (here d = 1). Quasi-Monte Carlo (lecture Part E, quasi-random points) keeps the even spread without a product grid: Halton or Sobol' points fill [0,1)^d evenly for any m, give errors close to m^-1 in low dimension, and a random shift (RQMC) restores an unbiased estimate with a standard error. The gain shrinks as d grows but does not vanish.

## Benchmark (lab slides 6–7)

`results/results.csv`: version (sums, welford, grid), m = 10 to 1000000, seed 42 (empty for grid), repeat 1–3 after a warm-up, phase (draws, estimate on a pre-generated list, total = draws + estimate), seconds (`time.perf_counter`), estimate, standard_error, plus peak_bytes for the optional tracemalloc rows. Medians are in `notes/bench_summary.txt`. √m × SE settles at 14.402 (random, m = 1000000), near σ_Y ≈ 14.4. Cost per path is about 0.5–1.2 µs for m ≥ 100, roughly constant (Θ(m)). At m = 1000000 tracemalloc reports a peak of 3156 bytes when the draws are streamed from the generator and 32449224 bytes when they are stored in a list first.

## AI record

Claude Code wrote tests, code, benchmark and this README under prompts from a planning chat (Claude); I confirmed every checkpoint. Codex wrote 14 independent blind tests from the task text only (`check/`); they pass against the submitted code (`check/LAST_CHECK.json`). Accepted: test-first structure, clamp in version 1, Welford version, exact Black–Scholes reference. Corrected: "K = 109" on slide 3, which Claude Code had read as 10^9; the planning chat's review found it, I confirmed it (now tested with K = 109 and the seven zero draws, 10^9 kept as extra). The benchmark "total", first a separate streamed pass; an independent review agent found the deviation from slide 6, I confirmed it (now draws + estimate). Rejected: skipping exp for out-of-the-money draws (small gain, not kept for minimal code), binding locals in normal_draws (no consistent speed-up measured, reverted), command-line options, plots, extra summary files. Details: `notes/AI_LOG.md`.
