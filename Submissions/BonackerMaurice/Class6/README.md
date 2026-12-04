# Class 6 lab: PriceCallMC on synthetic draws

Tests: `python -m unittest test_mc -v` (the same tests run on both pricer versions).
Benchmark: `python bench.py` writes `results.csv` (about 10 s) and prints the tracemalloc peaks.

## Sums → Welford
`price_call_mc_welford` replaces the running sums s, s2 with Welford's update (k, mean, M) and returns σ̂² = M/(m − 1); `price_call_mc_sums` is kept unchanged.
Why: s2 − m·Ĉ² subtracts two nearly equal numbers. With seven draws Z = 0 it rounds to about −4e-15, so the sums version needs a clamp at 0. Welford adds only d·(y − mean) ≥ 0, so M can't go negative and needs no clamp.

## Grid vs random draws (Welford pricer, `accuracy` rows of results.csv)

| m | grid \|Ĉ − 9.9251\| | random (seed 42) \|Ĉ − 9.9251\| | reported SE (random) | reported SE (grid) |
|---|---|---|---|---|
| 10 | 0.428 | 3.41 | 3.140 | 4.325 |
| 10² | 0.0375 | 0.0210 | 1.574 | 1.429 |
| 10³ | 0.00366 | 0.709 | 0.490 | 0.455 |
| 10⁴ | 0.000403 | 0.0157 | 0.144 | 0.144 |
| 10⁵ | 0.0000818 | 0.0264 | 0.0457 | 0.0456 |

1. **Which error falls faster?** The grid error does. It shrinks by a factor of 11.4, 10.2 and 9.1 for each ×10 in m, so it falls like 1/m. The last ratio (4.9) is limited by the rounded target, because 9.9251 differs from the exact value from `black_scholes_call`, 9.925054, by 5e-5. The random error falls like 1/√m: its SE shrinks by about √10 ≈ 3.2 for each ×10 (3.4 and 3.2 for 10³ → 10⁴ → 10⁵). The single-seed error itself jumps around (0.021, 0.709, 0.016, 0.026).
2. **Is the reported SE meaningful?** No. On the grid the formula still returns σ̂_Y/√m (0.0456 at 10⁵), but the actual error is 0.0000818, more than 500× smaller. Nothing is random, so the SE doesn't measure the error. A seed means nothing either: `grid_draws` has none, and every "seed" gives the same draws. In the coverage test, all 200 intervals would be identical. At m = 10³ the error is 0.00366, far inside ±1.96·0.455, so all 200 would contain 9.9251. That gives 200, outside the expected 184–196.
3. **Twelve dimensions?** A grid with 10 values per dimension needs 10¹² points. With n points per axis, the 1/n error per dimension becomes m^(−1/12) for m = n¹² points, far slower than the random m^(−1/2) for any dimension. So a grid only beats random draws in very low dimension (here d = 1). Quasi-Monte Carlo (Sobol) spreads any number m of points evenly over the cube without a full product grid. Its error is close to 1/m, with a (log m)^d factor, and it avoids the curse of dimensionality that kills the grid.

## Benchmark (random draws, seed 42; median of 3 repeats after a warm-up, from results.csv)

| m | draws (s) | estimate sums (s) | estimate Welford (s) | total sums, ns/path | total Welford, ns/path | √m·SE |
|---|---|---|---|---|---|---|
| 10³ | 0.0002 | 0.0001 | 0.0002 | 380 | 461 | 15.49 |
| 10⁴ | 0.0022 | 0.0013 | 0.0020 | 357 | 427 | 14.41 |
| 10⁵ | 0.0197 | 0.0123 | 0.0172 | 312 | 358 | 14.44 |
| 10⁶ | 0.2227 | 0.1263 | 0.1576 | 342 | 383 | 14.40 |

The cost per path stays roughly constant, so the cost is Θ(m). √m·SE settles at σ_Y ≈ 14.4. Welford's estimation is about 25–55 % slower than the sums version: it does one division per draw and updates on every draw, including zero payoffs.
Memory at m = 10⁶ (printed by bench.py): peak traced bytes are 3,336 for streamed draws (generator) and 32,449,896 for stored draws (list).
