# Class 6 lab: PriceCallMC on synthetic draws (Müller Alexandra)

Python standard library only; tests and benchmark were run with Python 3.14.5 on my Windows laptop.

```
python -m unittest -v test_mc     # 16 tests, all pass (test_before.txt: failing run before the pricers existed)
python benchmark.py               # writes results.csv and memory.csv
```

Files: `mc.py` (random and grid draws, Black–Scholes, both pricers), `test_mc.py`,
`benchmark.py`, `results.csv` (raw timings and accuracy, every repeat), `memory.csv`.

## Hand trace (Class 6 slides, Z = 0.5, −1, 1.5, 0, −0.5)

Matches "One complete execution" in the Class 6 slides (S_T 112.75, 83.53, 137.71, 102.02, 92.31;
Ĉ = 10.08, σ̂_Y = 15.48, standard error 6.92). The slides discount the average payoff, here each
payoff is discounted; the factor is constant, so the result is the same.

| Z | S_T = 100·e^(0.02 + 0.2Z) | Y = e^(−0.04)·max(S_T − 100, 0) |
|---|---|---|
| 0.5 | 112.7497 | 12.2498 |
| -1 | 83.5270 | 0.0000 |
| 1.5 | 137.7128 | 36.2340 |
| 0 | 102.0201 | 1.9409 |
| -0.5 | 92.3116 | 0.0000 |

Ĉ = 50.4247 / 5 = 10.0849; Σ(Y − Ĉ)² = 958.199; σ̂² = 958.199 / 4 = 239.550; standard error = √(239.550 / 5) = 6.9217.
Seven draws Z = 0: every Y = e^(−0.04)(100·e^0.02 − 100) = 1.9409, so Ĉ = 1.9409 and the spread is 0.

## Revision: running sums → Welford

`price_call_mc` keeps s and s2 and computes (s2 − m·Ĉ²)/(m−1). For equal payoffs this
difference should be 0 but rounding gives −3.6e-15 for seven draws and −8.7e-7 for 100,000
draws, so the variance is clamped at 0. `price_call_mc_welford` updates the mean and
M = Σ(Y − Ȳ)² and never subtracts two large sums; M stays exactly 0 for equal payoffs (new
test). All earlier tests are unchanged and pass for both versions. Cost: Welford is slower
(estimate at m = 10⁶: 0.208 s vs 0.108 s, median of 3): it adds a division per draw and must
update its state for every draw, also those with payoff 0.

## Benchmark (my laptop, seed 42, median of 3 repeats after a warm-up)

| version | m | generate s | estimate s | total s | estimate ns/path |
|---|---|---|---|---|---|
| sums | 1,000 | 0.0002 | 0.0001 | 0.0003 | 95 |
| sums | 10,000 | 0.0016 | 0.0009 | 0.0036 | 86 |
| sums | 100,000 | 0.0272 | 0.0123 | 0.0385 | 123 |
| sums | 1,000,000 | 0.2663 | 0.1081 | 0.2606 | 108 |
| welford | 1,000 | 0.0002 | 0.0002 | 0.0003 | 188 |
| welford | 10,000 | 0.0030 | 0.0024 | 0.0050 | 243 |
| welford | 100,000 | 0.0195 | 0.0226 | 0.0603 | 226 |
| welford | 1,000,000 | 0.2479 | 0.2080 | 0.4406 | 208 |

Accuracy of the benchmark runs (seed 42, same draws for both versions):

| version | m | Ĉ | standard error | abs(Ĉ − 9.9251) | √m × s.e. |
|---|---|---|---|---|---|
| sums | 1,000 | 10.6343 | 0.4899 | 0.7092 | 15.49 |
| sums | 10,000 | 9.9094 | 0.1441 | 0.0157 | 14.41 |
| sums | 100,000 | 9.9515 | 0.0457 | 0.0264 | 14.44 |
| sums | 1,000,000 | 9.9144 | 0.0144 | 0.0107 | 14.40 |
| welford | 1,000 | 10.6343 | 0.4899 | 0.7092 | 15.49 |
| welford | 10,000 | 9.9094 | 0.1441 | 0.0157 | 14.41 |
| welford | 100,000 | 9.9515 | 0.0457 | 0.0264 | 14.44 |
| welford | 1,000,000 | 9.9144 | 0.0144 | 0.0107 | 14.40 |

Estimation time per path stays roughly constant (86–123 ns for sums, 188–243 ns for Welford,
over m = 10³…10⁶), consistent
with Θ(m); generation takes about as long as estimation. √m × standard error settles at
14.4 (14.40 at m = 10⁶). Memory at m = 10⁶ (tracemalloc peak): 2.8 KB when draws are
streamed from the generator, 32.5 MB when stored as a list first.

## Grid draws: answers

| m | grid error | random error (seed 42) | reported s.e. |
|---|---|---|---|
| 10 | 0.43 | 3.41 | 4.33 / 3.14 |
| 10² | 0.037 | 0.021 | 1.43 / 1.57 |
| 10³ | 0.0036 | 0.71 | 0.46 / 0.49 |
| 10⁴ | 0.00036 | 0.016 | 0.144 / 0.144 |
| 10⁵ | 0.000036 | 0.026 | 0.046 / 0.046 |
| 10⁶ | 0.0000036 | 0.011 | 0.014 / 0.014 |

Grid errors are measured against the exact Black–Scholes value 9.925054; against the
rounded 9.9251 they flatten at about 5e-5.

- **Rate:** the grid error falls by 10× per 10× more points, i.e. about m⁻¹ (log–log slope −1).
  The random error falls like m^(−1/2) on average and is noisy. In one dimension the grid wins.
- **Standard error:** no longer meaningful. The grid points are not independent draws, so the
  formula still reports σ̂/√m (0.46 at m = 10³) while the actual error is 0.0036, over 100× smaller.
- **Seed:** has no meaning; the grid is deterministic. The coverage test would compute the same
  interval 200 times; it contains 9.9251 (error 0.0036 vs half-width 1.96 × 0.46 at m = 10³), so it
  reports 200 of 200: a statement about one interval, not a 95% coverage rate. A random shift of
  the grid (randomized QMC, Cranley–Patterson) would give a seed a meaning again and, over R shifts,
  a valid standard error.
- **12 dimensions:** a grid with 10 values per dimension needs 10¹² points; a grid with only 2
  values per dimension already needs 4,096. The cost grows exponentially in d, while the Monte Carlo
  error is m^(−1/2) in any dimension, so a full grid only pays off in very low dimensions, as here
  with d = 1. Quasi-Monte Carlo keeps the even spread without a full grid: Halton or Sobol' points
  have discrepancy O((log m)^d / m) (Koksma–Hlawka), which for d = 12 is a weak bound, so the gain
  has to be measured, as in the class's Asian-option example.

## Speed-up (after the revision, tests unchanged)

S_T > K exactly when Z > z* = ln(K/a)/b, so draws with Z ≤ z* (payoff 0, about 46% here) skip
`exp`; the sums version skips them completely. Discounting is a constant factor and is applied once
at the end. Estimates and standard errors are unchanged up to about 1e-13; all 16 tests pass.
On my laptop, estimation at m = 10⁶ went from 0.205 s to 0.108 s (sums) and from 0.247 s to
0.208 s (Welford), median of 3. The results before the speed-up are in commit 89b2207.
Draw generation, fixed by the task to `NormalDist().inv_cdf`, is unchanged.

## AI record

Code and README drafted with Claude (Anthropic) at my direction; I ran every test and the
benchmark on my machine and checked the hand values (trace 10.0849 / 6.9217, seven draws 1.9409).
Accepted: unittest instead of pytest (standard library only), clamping s2 − m·Ĉ² at 0, Welford as
on the slide, the extra constant-payoff test, and the z* speed-up (measured before and after). Corrected during the lab: the test-log command
(PowerShell turned the test output into errors and wrote an empty file; replaced by `cmd /c`).

Unfinished: nothing.
