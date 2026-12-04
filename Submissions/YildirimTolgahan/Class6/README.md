# Class 6 lab: `PriceCallMC` on synthetic draws

Tolgahan Yildirim. Python 3.12 or newer (`math.sumprod`), standard library only. From this folder:

    python -m unittest -v     # 12 tests, about 1 second
    python bench.py           # about 15 seconds; writes results.csv

The tests were written first and failed against stubs.

## Revision

`price_call_mc_sums` (version 1) keeps the sums s and s2 as on the slide; s2 - m*C^2 subtracts two
nearly equal numbers, so it is clamped at 0. `price_call_mc` (version 2) applies Welford's update to
blocks of 4,096 draws instead of single draws: the merge formula is the same, and the sums inside a
block run in C. Draws whose payoff is zero are skipped before `exp` and merged at the end. Version 2
is stable where version 1 is not (constant draws: standard error not 0 in 82 of 200 cases; S0 = 1e6,
K = 1, sigma = 1e-7: 0.003299 instead of 0.003267), and about twice as fast.

## Benchmark (seed 42, median of 3, Windows 11)

| m | draws (s) | version 1 (s) | version 2 (s) | estimate | std. error | error to 9.9251 | sqrt(m) x s.e. |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1,000 | 0.0003 | 0.0002 | 0.0002 | 10.63435 | 0.489917 | 0.70925 | 15.49 |
| 10,000 | 0.0028 | 0.0023 | 0.0014 | 9.90939 | 0.144142 | 0.01571 | 14.41 |
| 100,000 | 0.0458 | 0.0430 | 0.0251 | 9.95149 | 0.045677 | 0.02639 | 14.44 |
| 1,000,000 | 0.4085 | 0.4302 | 0.2291 | 9.91438 | 0.014402 | 0.01072 | 14.40 |

Seconds per path are roughly constant: Θ(m). Peak traced memory at m = 1e6: 0.4 MB streamed
(one block), 32.7 MB stored. In results.csv version 2 is labelled `welford`.

## Grid

- Error to Black-Scholes for m = 10 ... 1e5: grid 0.428, 0.0374, 0.00362, 0.000356, 0.0000355, a
  factor 10 per decade: rate 1/m. Random draws (3.41, 0.0209, 0.709, 0.0157, 0.0264) show no clean
  rate from one seed; their standard error falls like 1/sqrt(m).
- The reported standard error is not meaningful for the grid: it assumes independent draws (0.455 at
  m = 1,000, actual error 0.0036). A seed has no meaning; the coverage test would give 200 of 200.
- 12 dimensions with 10 values each need 10^12 points. A grid wins only in low dimension;
  quasi-Monte Carlo uses low-discrepancy sequences for that reason.

## AI record

Written with Claude Code, guided by a planning handout also generated with Claude. Accepted: the
block-wise version 2, the exact-reference test over 300 random parameter sets. Corrected after
testing hostile inputs: version 1 counted a NaN draw as a zero payoff; a first version 2 crashed for
extreme parameters. Rejected: the handout's timings, which did not reproduce. Nothing is unfinished.
