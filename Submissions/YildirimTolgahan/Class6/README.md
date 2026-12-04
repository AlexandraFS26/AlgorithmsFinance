# Class 6 lab: `PriceCallMC`

Tolgahan Yildirim. Python 3.13+ (`math.fma`, `math.sumprod`), standard library only. Run
`python -m unittest -v` (13 tests) and `python bench.py` (writes `results.csv`). The tests were
written first and failed against stubs.

## Revision

Version 1 (`price_call_mc_sums`) keeps the sums s and s2 as on the slide; s2 - m*C^2 subtracts two
nearly equal numbers and has to be clamped at 0. Version 2 (`price_call_mc`) applies Welford's update
to blocks of 4,096 draws instead of single draws, so the sums inside a block run in C. Draws whose
payoff is zero are skipped before `exp` and merged at the end with the same formula. This is not the
per-draw update of the slide but its merge form; with blocks of one draw the two are identical.
Version 2 avoids the cancellation of version 1 (which gives a nonzero standard error for constant
draws in 82 of 200 cases) and needs about half the time.

## Benchmark (seed 42, median of 3, Windows 11)

| m | draws (s) | version 1 (s) | version 2 (s) | estimate | std. error | error to 9.9251 | sqrt(m) x s.e. |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1,000 | 0.0003 | 0.0002 | 0.0001 | 10.63435 | 0.489917 | 0.70925 | 15.49 |
| 10,000 | 0.0025 | 0.0020 | 0.0011 | 9.90939 | 0.144142 | 0.01571 | 14.41 |
| 100,000 | 0.0294 | 0.0294 | 0.0152 | 9.95149 | 0.045677 | 0.02639 | 14.44 |
| 1,000,000 | 0.2840 | 0.2689 | 0.1373 | 9.91438 | 0.014402 | 0.01072 | 14.40 |

Seconds per path are roughly constant (version 2: 1.1e-7 to 1.5e-7): the cost is Θ(m). Drawing costs
more than estimating; the lab prescribes `inv_cdf`, so that part stays. In `results.csv` version 2 is
labelled `welford`; phase `streamed` is the pricer fed by the generator. Peak traced memory at
m = 1e6: 0.3 MB streamed, 32.6 MB stored.

## Grid

- |C_m - 9.9251| for m = 10 ... 1e5: grid 0.428, 0.0375, 0.00366, 0.000403, 0.0000818; random
  3.41, 0.021, 0.709, 0.0157, 0.0264. The grid error falls like 1/m; the last two values are
  limited by the rounding of 9.9251 (against unrounded Black-Scholes: 0.000356, 0.0000355). One
  seed shows no clean rate for random draws; their standard error falls like 1/sqrt(m).
- The standard error is not meaningful for the grid (0.455 reported, 0.0037 actual at m = 1,000).
  A seed has no meaning; the coverage test would give 200 of 200.
- 12 dimensions with 10 values each need 10^12 points: a grid wins only in low dimension, which is
  why quasi-Monte Carlo uses low-discrepancy sequences.

## AI record

Written with Claude Code, including a review pass. Accepted: block-wise version 2. Corrected:
version 1 counted a NaN draw as a zero payoff; version 2 lost accuracy for very small sigma and
could return -7e-14 at break-even. Rejected: timings suggested by the AI that did not reproduce.
