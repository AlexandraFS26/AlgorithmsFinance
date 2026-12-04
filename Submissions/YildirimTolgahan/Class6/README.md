# Class 6 lab: `PriceCallMC` on synthetic draws

Tolgahan Yildirim. Python 3.13, standard library only. From this folder:

    python -m unittest -v     # 11 tests, about 2 seconds
    python bench.py           # about 40 seconds; writes results.csv

`mc.py`: `normal_draws`, `grid_draws`, `black_scholes_call`, `price_call_mc_sums` (version 1) and
`price_call_mc` (version 2). The tests were written first and all 11 failed against stubs.

## Revision

Version 1 keeps the sums s and s2 as on the slide. s2 - m*C^2 subtracts two nearly equal numbers, so
it can turn negative by rounding and has to be clamped at 0. Version 2 uses Welford's update, which
only adds non-negative terms. It also skips draws with z <= log(K/a)/b, whose payoff is zero, before
calling `exp`, and merges those zeros at the end with the formula for combining two groups.
All shared tests pass on both versions. Version 1 fails two of the tests added with the revision:
constant draws (standard error not 0 in 82 of 200 cases) and S0 = 1e6, K = 1, sigma = 1e-7 (standard
error 0.003299 instead of 0.003267). I left version 1 as it is.

## Benchmark (seed 42, median of 3, Windows 11, machine not idle)

| m | draws (s) | sums (s) | Welford (s) | estimate | std. error | error to 9.9251 | sqrt(m) x s.e. |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1,000 | 0.0016 | 0.0015 | 0.0010 | 10.63435 | 0.489917 | 0.70925 | 15.49 |
| 10,000 | 0.0226 | 0.0148 | 0.0135 | 9.90939 | 0.144142 | 0.01571 | 14.41 |
| 100,000 | 0.2074 | 0.1583 | 0.1470 | 9.95149 | 0.045677 | 0.02639 | 14.44 |
| 1,000,000 | 1.8281 | 1.3510 | 1.1026 | 9.91438 | 0.014402 | 0.01072 | 14.40 |

Seconds per path stay between 1.0e-6 and 1.6e-6 for estimation: the cost is Θ(m). Peak traced
memory at m = 1e6: 3,296 bytes streamed (generator), 32,450,428 bytes stored (list).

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
Claude, served as guidance. Accepted: skipping zero payoffs in version 2,
the exact-reference test over 300 random parameter sets. Corrected: the handout's timings (0.074 s
at m = 1e6) did not reproduce on my machine; the table shows my own run. Rejected: patching version 1
beyond the clamp. Nothing is unfinished.
