# Class 6 lab: `PriceCallMC` on synthetic draws

Tolgahan Yildirim. Python 3.13, standard library only. From this folder:

    python -m unittest -v     # 11 tests, about 1 second
    python bench.py           # about 15 seconds; writes results.csv

`mc.py`: `normal_draws`, `grid_draws`, `black_scholes_call`, `price_call_mc_sums` (version 1) and
`price_call_mc` (version 2). The tests were written first and all 11 failed against stubs.

## Revision

Version 1 keeps the sums s and s2 as on the slide. s2 - m*C^2 subtracts two nearly equal numbers, so
it can turn negative by rounding and has to be clamped at 0. Version 2 uses Welford's update, which
only adds non-negative terms. It also skips draws at or below the break-even z, whose payoff is zero, before
calling `exp`, and merges those zeros at the end with the formula for combining two groups.
All shared tests pass on both versions. Version 1 fails two of the tests added with the revision:
constant draws (standard error not 0 in 82 of 200 cases) and S0 = 1e6, K = 1, sigma = 1e-7 (standard
error 0.003299 instead of 0.003267). Version 1 is not patched for these.

## Benchmark (seed 42, median of 3, Windows 11)

| m | draws (s) | sums (s) | Welford (s) | estimate | std. error | error to 9.9251 | sqrt(m) x s.e. |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1,000 | 0.0006 | 0.0005 | 0.0005 | 10.63435 | 0.489917 | 0.70925 | 15.49 |
| 10,000 | 0.0049 | 0.0048 | 0.0044 | 9.90939 | 0.144142 | 0.01571 | 14.41 |
| 100,000 | 0.0495 | 0.0456 | 0.0302 | 9.95149 | 0.045677 | 0.02639 | 14.44 |
| 1,000,000 | 0.4630 | 0.4200 | 0.3500 | 9.91438 | 0.014402 | 0.01072 | 14.40 |

Estimation takes 3.0e-7 to 5.5e-7 seconds per path at every m: the cost is Θ(m). Peak traced
memory at m = 1e6: 3,216 bytes streamed (generator), 32,450,340 bytes stored (list).

## Grid

Error to Black-Scholes for m = 10 ... 1e5: grid 0.428, 0.0374, 0.00362, 0.000356, 0.0000355; random
3.41, 0.0209, 0.709, 0.0157, 0.0264. The grid error falls by 10 per decade, rate 1/m. One seed shows
no clean rate for random draws; their standard error falls like 1/sqrt(m) (sqrt(m) x s.e. is flat).
Against the rounded 9.9251 the last grid error is 8.2e-5, because the rounding of 9.9251 dominates.
- The reported standard error is not meaningful for the grid: it assumes independent draws and gives
  0.455 at m = 1,000 where the actual error is 0.0036. A seed has no meaning, the grid is
  deterministic; the coverage test would give the same answer 200 times, here 200 of 200.
- 12 dimensions with 10 values each need 10^12 points. A grid wins only in low dimension; quasi-Monte
  Carlo keeps the even spread with low-discrepancy sequences whose size does not grow like 10^d.

## AI record

Code, tests and benchmark were written with Claude Code; a planning handout, also generated with
Claude, served as guidance. Accepted: skipping zero payoffs in version 2; an exact-reference test
over 300 random parameter sets. Corrected after a round of hostile inputs: version 1 counted a NaN
draw as a zero payoff; version 2 crashed in log(K/a) when a underflowed. Rejected: a block-wise
version using fsum and sumprod, about twice as fast but a third pricer and not minimal; the
handout's timings, which did not reproduce (the table is my own run). Nothing is unfinished.
