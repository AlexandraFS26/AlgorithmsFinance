# Class 6 lab: PriceCallMC on synthetic draws

Python standard library only. Run everything from this folder:
- Tests: `python -m unittest test_mc -v`. The same tests run on both pricer versions.
- Benchmark: `python bench.py`. It writes `results.csv` and prints the tracemalloc peaks.

`mc.py` has `normal_draws`, `grid_draws`, `black_scholes_call`, `price_call_mc_sums` and `price_call_mc_welford`. `price_call_mc`, the name on the slides, refers to the Welford version.

## Sums → Welford
`price_call_mc_welford` replaces the running sums s, s2 with Welford's update (k, mean, M) and returns σ̂² = M/(m − 1). `price_call_mc_sums` is kept with the same algorithm and results. Later, both versions were changed to share the input check and the constants in `_check_mu_vol`.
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
3. **Twelve dimensions?** A grid with 10 values per dimension needs 10¹² points. If the error per axis falls like 1/n with n points per axis, as on our 1-D grid, then m = n¹² points give an error of order m^(−1/12). That is far slower than the random m^(−1/2), which holds in any dimension. So a grid only beats random draws in very low dimension (here d = 1). Quasi-Monte Carlo (Sobol) spreads any number m of points evenly over the cube without a full product grid. Its error is typically close to 1/m for smooth integrands, so it avoids the curse of dimensionality that kills the grid.

## Benchmark (random draws, seed 42; median of 3 repeats after a warm-up, from results.csv)

| m | draws (s) | estimate sums (s) | estimate Welford (s) | total sums, ns/path | total Welford, ns/path | Ĉ | \|Ĉ − 9.9251\| | √m·SE |
|---|---|---|---|---|---|---|---|---|
| 10³ | 0.0001 | 0.0001 | 0.0001 | 256 | 279 | 10.6343 | 0.7092 | 15.49 |
| 10⁴ | 0.0015 | 0.0014 | 0.0015 | 289 | 337 | 9.9094 | 0.0157 | 14.41 |
| 10⁵ | 0.0150 | 0.0130 | 0.0147 | 298 | 333 | 9.9515 | 0.0264 | 14.44 |
| 10⁶ | 0.2075 | 0.1276 | 0.1834 | 334 | 385 | 9.9144 | 0.0107 | 14.40 |

Ĉ, the error and √m·SE are the same for both versions to the digits shown. The cost per path stays roughly constant, so the cost is Θ(m). √m·SE settles at σ_Y ≈ 14.4. Welford's estimation is 8–44 % slower than the sums version: it does a division and an update on every draw, including zero payoffs, which the sums version skips.
Memory at m = 10⁶ (printed by `python bench.py`, not stored in results.csv, which has no column for bytes): peak traced bytes are 3,248 for streamed draws (generator) and 32,449,584 for stored draws (list).

**Speed-ups (all saved estimates and standard errors matched the previous run):**
- `normal_draws` is now one C-level pipeline, `islice(map(inv_cdf, filter(None, iter(random, -1.0))), m)`, instead of a Python loop. `filter` drops u = 0 just like drawing again, and the draws are identical (checked at 10⁶, seed 42).
- Both pricers precompute z* = (ln K − μ)/vol, because S_T > K when z > z*. Paths at or below z* get payoff 0 without calling exp.
  - On the exp branch, `max(…, 0.0)` still clamps the payoff. Rounding can put z just above z* while exp(μ + vol·z) − K comes out slightly negative: without the clamp, Welford returned −3.4e-15 for K = 19 and two draws z = −8.403656034108254. That case is now a regression test.
- Compared with the results.csv of commit 4d58603:
  - draws are 1.11–1.58× faster
  - sums estimation is 0.94–1.19×, so no clear gain
  - Welford estimation is 1.07–1.43× faster

  Timings move between runs by up to about 20 %. For example, draws at 10⁶ took 0.1736 s in the previous run and 0.2075 s in this one with unchanged code, so read these ratios as rough.

## AI record
Tool: Claude Code (Claude Opus 5.5), in two sessions: A wrote the spec and tests, B wrote `mc.py` and `bench.py`. A third, fresh session reviewed the code. The agents followed a local instruction file (not published).
- **Accepted:**
  - The spec and tests with independently derived expected values (A).
  - `mc.py`: the draws, Black–Scholes and the sums pricer, then the Welford revision and `grid_draws` (B).
  - `bench.py` and the grid answers. Every README number was recomputed from results.csv.
- **Corrected:**
  - The seven-draw test allowed SE ≤ 1e-6. It was tightened to the exact formula ± 1e-12 and SE ≤ 1e-12 on both versions.
  - The duplicated input check and constants were moved into one helper, and the benchmark was rerun on the final code.
  - Review fixes: added the slides' name `price_call_mc`, made the helper's name say it checks, and fixed README numbers and wording that didn't match results.csv or the code.
- **Rejected:**
  - Two equivalent first drafts of `mc.py` were written in parallel. The one already committed was kept and the other was discarded.
  - These review suggestions:
    - Removing the duplicated draws rows in results.csv. Each version keeps its own draws, estimate and total rows, so its total can be read on its own.
    - Saving the memory peaks to the CSV. The task fixes the CSV columns.
