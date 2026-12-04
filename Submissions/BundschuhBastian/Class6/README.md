# Class 6 lab: PriceCallMC

Standard library only (Python 3.11). S0 = K = 100, r = 4 %, σ = 20 %, T = 1; Black-Scholes C = 9.9251.

## How to run
```
python3 -m unittest -v test_mc   # 11 tests, both pricers
python3 bench.py                 # writes results.csv, prints medians, grid vs random, memory
```
Tests were written first and failed before implementation.
`mc.py`: `normal_draws`, `grid_draws`, `black_scholes_call`, `price_call_mc_sums` (version 1), `price_call_mc_welford` (version 2).

## What changed in version 2
Version 1 keeps s and s2 and uses (s2 − s²/m)/(m−1), which can be slightly negative from rounding, so it is clamped at 0. Welford updates the mean and M = Σ(Y − Ȳ)² per draw, so there is no cancellation and no clamp. Same tests, same results (the benchmark asserts identical output), about 19 % slower in total and 43 % in estimation (m = 1e6). 30 equal draws: sums SE 9.5e-9 instead of 0, Welford exactly 0 (test added after revision).
Speed: payoff as a·exp(vol·z) − K, discount applied once, zero payoffs skipped in sums, locals bound; results equal to ~1e-13.

## Grid questions (seed 42)
| m | grid abs. error vs exact BS (9.925053717) | grid SE | random abs. error vs exact BS (9.925053717) | random SE |
|---|---|---|---|---|
| 10 | 0.428 | 4.33 | 3.406 | 3.14 |
| 100 | 0.0374 | 1.43 | 0.0209 | 1.57 |
| 1e3 | 0.00362 | 0.455 | 0.709 | 0.490 |
| 1e4 | 0.00036 | 0.144 | 0.0157 | 0.144 |
| 1e5 | 0.00004 | 0.0456 | 0.0264 | 0.0457 |

- **Which error falls faster?** The grid's. The log-log slope of |error| against m over 10…1e5 is −1.02 for the grid (error ÷10 per ×10 in m) and −0.53 for random draws (≈ −½, the 1/√m rate, but erratic: m = 1e3 is worse than m = 100).
- **Is the SE still meaningful?** No. With grid draws it only measures the spread of the payoffs and shrinks like 1/√m (√m·SE ≈ 14.4 = σ_Y, as for random draws), while the real error falls like 1/m, so the SE overstates the error. At m = 1e5 (`results.csv`): |Ĉ − exact BS| = 0.0000355, SE = 0.0456. 9.9251 is rounded by 4.6e-5, which would dominate the grid error at m = 1e5 (8.2e-5 vs 3.6e-5); against 9.9251 the least-squares slope is −0.94 instead of −1.02.
- **What does a seed mean now?** Nothing: the grid has no randomness, so every seed gives the same draws.
- **What would the coverage test give?** The grid has no randomness, so all 200 intervals are identical and the count can only be 0 or 200. It is 200 here because the grid error at m = 1000 (0.0036) is far below 1.96·SE (0.89). So the coverage test tests nothing.
- **12 dimensions:** 10 values per dimension need 10¹² points. A grid's cost grows exponentially with the dimension, while random draws keep the 1/√m rate in any dimension. A grid beats random draws in one or a few dimensions, but not for a 12-draw monthly path. Quasi-Monte Carlo uses low-discrepancy sequences (e.g. Sobol) that fill d dimensions evenly without a full grid, with error close to 1/m instead of 1/√m.

## Benchmark (median of 3, m = 1e6, seconds)
| version | draws | estimate (list passed in) | total (generator) |
|---|---|---|---|
| sums | 0.088 | 0.064 | 0.147 |
| welford | 0.088 | 0.091 | 0.176 |
| grid | 0.083 | 0.057 | 0.136 |

Time is ≈×10 per ×10 in m for m ≥ 1e5, so seconds per path are constant and the cost is Θ(m). Total ≈ draws + estimate. √m·SE settles at 14.40 (σ_Y ≈ 14.4). All repeats are in `results.csv`.
Memory at m = 1e6 (tracemalloc peak): generator ≈ 0 MB, list 32 MB, with identical results.

## AI record
Claude Code (Sonnet 5.5) wrote the code, tests and this README; I reviewed it. Claude (chat) used for a draft and to transcribe the slide spec.
- Accepted: the test-first order (tests run and seen failing with `ModuleNotFoundError` before `mc.py` existed), the two pricers, the benchmark script.
- Corrected: Claude Code's first guess of the five trace draws was wrong and was corrected from the slides (Z = (0.5, −1, 1.5, 0, −0.5)); the signature `(S0, K, r, sigma, T, draws)` was fixed the same way. The first README answered the grid questions without seeing the slides and omitted the seed, coverage and 12-dimension questions; it was rewritten from the slides. The first CSV had no `grid` version.
- Speed changes suggested by Claude (chat), partly seen in a public submission in the course repo.
- Rejected: none recorded.
