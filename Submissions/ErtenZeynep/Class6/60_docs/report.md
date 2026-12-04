# PriceCallMC Results Report

## Scope and method

The running case is `S0 = K = 100`, `r = 0.04`, `sigma = 0.20`, and `T = 1`, with the task's rounded Black-Scholes reference `9.9251`. `normal_draws` uses `random.Random(seed)` followed by `NormalDist().inv_cdf`; `grid_draws` uses midpoint probabilities. Both pricers consume any iterable without storing or mutating it. The baseline uses running sums, while the revision uses Welford's online variance update. Both are `O(m)` time and `O(1)` auxiliary estimator memory.

## Five-draw trace

The independent trace uses `Z = (0.5, -1, 1.5, 0, -0.5)`. Values below are calculated from the discounted payoff before consulting either implementation.

| Z | Terminal price | Discounted payoff Y | Running s | Running s2 |
|---:|---:|---:|---:|---:|
| 0.5 | 112.749685 | 12.249763 | 12.249763 | 150.056690 |
| -1.0 | 83.527021 | 0.000000 | 12.249763 | 150.056690 |
| 1.5 | 137.712776 | 36.234037 | 48.483800 | 1462.962150 |
| 0.0 | 102.020134 | 1.940923 | 50.424724 | 1466.729334 |
| -0.5 | 92.311635 | 0.000000 | 50.424724 | 1466.729334 |

The resulting estimate is `10.0849447` and the standard error is `6.9217006`, matching the required values within `1e-4`.

## Correctness

The final user-reported suite was `32 passed in 0.66s`. It covered the hand trace, seven equal payoffs, extreme strike, invalid inputs, arbitrary iterables, immutability, Black-Scholes, seeded draw and price reproducibility, inverse-CDF zero rejection, distribution checks, confidence-interval coverage, grid order, and agreement between both pricers.

Across all benchmark sizes and repeats, the largest sums-versus-Welford difference was `3.52e-13` in the estimate and `5.55e-16` in the standard error. These are floating-point ordering effects, not economically meaningful differences.

## Accuracy

Random rows use Welford with seed 42. The standard error reported for grid rows is shown because the unchanged pricer computes it, but it does not have a sampling-error interpretation for deterministic points.

| Method | m | Estimate | Standard error | Absolute error | sqrt(m) x SE |
|---|---:|---:|---:|---:|---:|
| Grid | 10 | 9.496763 | 4.325431 | 0.428337 | 13.6782 |
| Random | 10 | 6.519142 | 3.140379 | 3.405958 | 9.9307 |
| Grid | 100 | 9.887643 | 1.429446 | 0.037457 | 14.2945 |
| Random | 100 | 9.904145 | 1.573540 | 0.020955 | 15.7354 |
| Grid | 1000 | 9.921436 | 0.455394 | 0.003664 | 14.4008 |
| Random | 1000 | 10.634349 | 0.489917 | 0.709249 | 15.4925 |
| Grid | 10000 | 9.924697 | 0.144162 | 0.000403 | 14.4162 |
| Random | 10000 | 9.909393 | 0.144142 | 0.015707 | 14.4142 |
| Grid | 100000 | 9.925018 | 0.045594 | 0.000082 | 14.4182 |
| Random | 100000 | 9.951490 | 0.045677 | 0.026390 | 14.4444 |

The endpoint log-ratio rate is approximately `m^-0.93` for the one-dimensional grid and `m^-0.53` for seed-42 random draws. Intermediate random errors are non-monotone, as expected from one fixed random sequence. Grid accuracy eventually approaches the precision limit imposed by comparing with a reference rounded to four decimals. For random draws, `sqrt(m) x SE` settles near the required payoff standard deviation of about `14.4`.

## Runtime

Times are medians of three repeats after one warm-up. Generation and estimation were timed separately; total is their sum. Version order alternated between repeats, and each version received identical values generated from seed 42.

| Version | m | Generation (s) | Estimation (s) | Total (s) |
|---|---:|---:|---:|---:|
| Sums | 1000 | 0.000393 | 0.000336 | 0.000733 |
| Welford | 1000 | 0.000398 | 0.000316 | 0.000728 |
| Sums | 10000 | 0.003812 | 0.003203 | 0.006988 |
| Welford | 10000 | 0.003653 | 0.003090 | 0.006962 |
| Sums | 100000 | 0.037189 | 0.032126 | 0.069408 |
| Welford | 100000 | 0.037870 | 0.030402 | 0.069072 |
| Sums | 1000000 | 0.241753 | 0.156769 | 0.398523 |
| Welford | 1000000 | 0.252846 | 0.149444 | 0.418612 |

Runtime grows approximately linearly and seconds per path remain of the same order. Neither estimator has an asymptotic runtime advantage; Welford is retained for numerical stability.

## Memory

At `m = 1000000`, separate tracemalloc runs measured `3328` peak traced bytes for streamed draws and `32450976` bytes for a stored list. Both produced estimate `9.914382974964779` and standard error `0.014401733646959795`. Streaming therefore preserves `O(1)` draw storage, while the list uses `O(m)` memory.

## Grid interpretation

The deterministic grid has no seed and no repeated-sampling distribution, so its reported standard error and a standard 95% coverage test are not meaningful. In 12 dimensions, 10 grid values per dimension require `10^12` points. A tensor grid therefore loses its one-dimensional advantage; quasi-Monte Carlo targets higher-dimensional integration with low-discrepancy point sets rather than the full Cartesian product.

## Limitations and provenance

- The Black-Scholes reference is rounded to four decimals, limiting fine-grid error interpretation.
- Timings and peak bytes are specific to the recorded local Windows environment.
- There is no external dataset; all inputs are synthetic and generated on demand.
- No dashboard was built because the task does not request one and explicitly prioritizes minimal code.
- Raw benchmark and memory measurements are in `50_results/raw/benchmark.csv` and `50_results/raw/memory.csv`.
- AI assistance covered requirement extraction, tests, implementation, measurement scripts, and documentation. Accepted and corrected suggestions are recorded in `60_docs/ai_log.md`.

## Final cleanup

The cleanup pass wrapped long expressions, centralized flat configuration parsing in `config_loader.py`, removed the duplicate test-side parser, and added the missing direct seeded-price test. No verified algorithm was replaced, and no benchmark result was edited manually.

