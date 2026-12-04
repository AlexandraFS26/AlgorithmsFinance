# Class 6 lab: PriceCallMC on synthetic draws

Jiaxin Huang. Python standard library only.

| File | Content |
|---|---|
| `draws.py` | `normal_draws(m, seed)` (inversion, seeded) and `grid_draws(m)` |
| `pricer.py` | `black_scholes_call`; `price_call_mc_sums` (version 1, two running sums); `price_call_mc` (version 2, Welford) |
| `test_pricer.py` | tests, run on both pricer versions |
| `benchmark.py` | timing, accuracy and memory; writes `results/raw.csv` |
| `results/raw.csv` | every repeat: version, m, seed, repeat, phase, seconds, estimate, standard error, peak bytes |

## How to run

```bash
cd Submissions/HuangJiaxin/Class6
python -m unittest -v     # 12 tests, OK (1 expected failure, see below)
python benchmark.py       # about 15 s
```

Measured on a MacBook Air, macOS 26.4.1, arm64, Python 3.14.7, 4 December 2026
(`results/environment.txt`).

## What changed in the revision, and why

* The tests were written first and failed (no `pricer.py` yet).
* Version 1 then crashed on seven draws Z = 0: all payoffs are equal, but
  `s2 - m*C^2` came out as -3.6e-15, so `sqrt` raised a math domain error. Two large,
  nearly equal numbers were subtracted. Version 1 now clamps the variance at 0.
* Version 2 uses Welford's update and never forms that difference. New test: payoffs
  near 1e8 that differ by about 10 (S0 = 1e8, K = 1, r = 0, sigma = 1e-7, the slide
  trace Z). The standard error by hand is 4.3012. Welford gives 4.30116; the two sums
  give 4.2895. That test is marked as an expected failure for version 1.
* Same estimates on the running case: both versions agree on every m in `raw.csv`.

## Results (seed 42; medians of 3 repeats)

| m | random: error | random: SE | grid: error | grid: "SE" |
|---:|---:|---:|---:|---:|
| 10 | 3.41 | 3.14 | 0.428 | 4.33 |
| 100 | 0.0209 | 1.57 | 0.0374 | 1.43 |
| 1,000 | 0.709 | 0.490 | 0.00362 | 0.455 |
| 10,000 | 0.0157 | 0.144 | 0.000356 | 0.144 |
| 100,000 | 0.0264 | 0.0457 | 0.0000355 | 0.0456 |
| 1,000,000 | 0.0107 | 0.0144 | 0.00000357 | 0.0144 |

Error = |estimate - 9.9251|. sqrt(m) x SE settles at 14.40 to 14.42 (sigma_Y about 14.4).

| m | draws | estimate (Welford) | total, streamed (Welford) | estimate (sums) |
|---:|---:|---:|---:|---:|
| 1,000 | 0.13 ms | 0.14 ms | 0.26 ms | 0.10 ms |
| 10,000 | 1.2 ms | 1.4 ms | 2.5 ms | 0.95 ms |
| 100,000 | 12 ms | 14 ms | 26 ms | 13 ms |
| 1,000,000 | 123 ms | 143 ms | 303 ms | 100 ms |

* Runtime is Theta(m): about 250 to 300 ns per path in total, from 10^3 to 10^6.
  Total time grows 1,170 times for 1,000 times more paths.
* Welford's estimation is about 1.4 times slower than the two sums (one division per
  draw), the price of not losing digits.
* Peak traced memory at m = 10^6: 2.8 KB with draws streamed from a generator, 32.4 MB
  with draws stored in a list. The pricer itself needs Theta(1) memory.

## Answers to the grid questions

1. **Which error falls faster?** The grid. Its error falls by a factor of 10 for each
   10 times more draws (0.0036, 0.00036, 0.000036, 0.0000036): rate about m^-1. The
   random error is noisy but follows its standard error, which falls by sqrt(10) = 3.16
   per step: rate m^-1/2. At m = 10^6 the grid is about 3,000 times more accurate.
2. **Is the reported standard error meaningful?** No. The formula still returns
   sd(Y)/sqrt(m) = 0.0144 at 10^6, but the grid error is 0.0000036: the points are not
   random, so the formula describes nothing. A seed means nothing either: every run gives
   the same points. In the coverage test all 200 "intervals" would be the same interval,
   so the count would be 200 here (it is much wider than the true error), never near 190.
3. **12 dimensions.** 10 values per dimension need 10^12 points. Even at 250 ns per
   point (a 12-draw path costs more) that is about 70 hours, and 10 values per axis is still coarse. A grid beats random
   draws only in low dimension. Quasi-Monte Carlo keeps the even spread without the full
   product: Halton or Sobol points fill [0,1)^d with any m, and the gain shrinks with d.

## My predictions before running

| Question | My prediction | Result |
|---|---|---|
| Grid: error per 10 times more m | divided by 100 | wrong: divided by 10 (rate 1/m) |
| Random: error per 10 times more m | divided by 10 | wrong: divided by 3.16 (rate 1/sqrt(m)) |
| Grid SE still meaningful? | no, same points every run | right |
| Points for 12 dimensions, 10 per axis | 10^12 | right |
| Time from m = 10^3 to 10^6 | 1,000 times | right (1,170 times) |

The seven-zero-draws question was answered by the crash in step 2 before I predicted it.

## Use of AI

Claude (Anthropic) wrote the code, tests, benchmark and this README with me, one commit per
lab step. I made the predictions above, ran the tests and the benchmark on my Mac and
submitted the pull request. Accepted: clamping the variance in version 1 and keeping it as
the "before" version; a Welford-only test, marked as an expected failure for version 1;
no dashboard, because the lab asks for none. Corrected or rejected: none.
