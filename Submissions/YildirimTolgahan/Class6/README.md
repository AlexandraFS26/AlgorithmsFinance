# Class 6 lab: `PriceCallMC`

Tolgahan Yildirim. Python 3.12+, standard library only. Run `python -m unittest -v` (12 tests) and
`python bench.py` (writes `results.csv`).

**Revision.** Version 1 (`price_call_mc_sums`) keeps the sums s and s2. Version 2 (`price_call_mc`)
applies Welford's update to blocks of draws: no cancellation, and 0.23 s instead of 0.43 s at m = 1e6.

**Grid.**
- Grid error falls like 1/m (0.428, 0.0374, 0.00362, 0.000356, 0.0000355 for m = 10 ... 1e5);
  random draws like 1/sqrt(m).
- The standard error is not meaningful for the grid (0.455 reported, 0.0036 actual at m = 1,000).
  A seed has no meaning; the coverage test would give 200 of 200.
- 12 dimensions with 10 values each need 10^12 points: a grid wins only in low dimension, which is
  why quasi-Monte Carlo uses low-discrepancy sequences.

**AI.** Written with Claude Code. Accepted: block-wise version 2. Corrected: version 1 counted a NaN
draw as a zero payoff. Rejected: timings suggested by the AI that did not reproduce.
