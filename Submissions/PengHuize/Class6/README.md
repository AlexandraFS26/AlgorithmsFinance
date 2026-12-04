# Class 6 Lab: PriceCallMC on synthetic draws

Python standard library only (tested with Python 3.9).

- `mc.py`: `normal_draws`, `grid_draws`, `black_scholes_call`, `price_call_mc_sums`, `price_call_mc_welford`
- `test_mc.py`: tests (both pricer versions run the same tests)
- `benchmark.py`: runtime, accuracy and memory benchmark; writes `results.csv`

## How to run

```
python3 -m unittest -v test_mc
python3 benchmark.py
```

Result: 13 tests, all pass; `test_small_variance_sums` is marked as an expected failure (see Revision).

## Revision: running sums -> Welford

The sums version computes the variance as `s2 - m*C^2`, the difference of two nearly equal large numbers.
With seven draws Z = 0 this gives -3.6e-15 (so `sqrt` fails) and needs a `max(..., 0)` guard;
with sigma = 1e-7, K = 1 its standard error is off by about 3%.
Welford accumulates only small deviations, `M` cannot become negative, and the error is about 2e-10.
Cost: estimation is about 10% slower (0.29 s vs 0.26 s at m = 10^6).

## Grid draws (seed 42 for random, Welford pricer)

| m | grid error | grid SE | random error | random SE |
|---|---|---|---|---|
| 10 | 4.28e-01 | 4.3254 | 3.41e+00 | 3.1404 |
| 100 | 3.75e-02 | 1.4294 | 2.10e-02 | 1.5735 |
| 1000 | 3.66e-03 | 0.4554 | 7.09e-01 | 0.4899 |
| 10000 | 4.03e-04 | 0.1442 | 1.57e-02 | 0.1441 |
| 100000 | 8.18e-05 | 0.0456 | 2.64e-02 | 0.0457 |

- **Rate.** The grid error falls about 10x per 10x in m, slope about -1 (error ~ 1/m).
  The random error is noisy and its SE falls by sqrt(10) per decade (~ 1/sqrt(m)), so the grid error falls faster.
  At m = 10^5 the grid error stalls at 8e-5 because 9.9251 is rounded: the exact Black-Scholes value is 9.925054.
  Against the exact value the grid error is 3.6e-5, which keeps the 1/m pattern.
- **Standard error.** It is no longer meaningful. It assumes independent draws, but grid points are not random.
  At m = 10^4 it reports 0.144 while the actual error is 0.0004.
  A seed means nothing, because every run gives the same number.
  The coverage test would give 200/200: one identical interval that is far too wide.
- **12 dimensions.** 10 values per dimension need 10^12 points. With N points in d dimensions a grid has N^(1/d)
  points per axis, so its error is about N^(-1/d), while Monte Carlo stays at N^(-1/2) in any dimension.
  A grid beats random draws only in very low dimension (here d = 1).
  Quasi-Monte Carlo (Sobol, Halton) spreads points evenly without a full product grid, giving error close to 1/N
  in moderate dimension. Like the grid it has no built-in standard error; randomised QMC restores one.

## Benchmark (`results.csv`, median of 3 repeats after a warm-up, m = 10^3 ... 10^6)

- Time per path is about 0.5 microseconds for every m and version: the cost is Theta(m).
- sqrt(m) x SE settles at 14.40 (sigma_Y ~ 14.4).
- Peak traced memory at m = 10^6 (tracemalloc): 3,616 bytes streamed (generator) vs 32,449,576 bytes stored (list).

## AI record

I used Claude (Claude Code) as a step-by-step tutor. Claude drafted the code and tests,
and I went through each line with it.
- Accepted: the test cases and tolerances (about 4 standard errors each); the `max(..., 0)` guard in the
  sums version after the seven-zero test failed; the extra small-variance test showing why Welford is needed.
- Checked independently: the expected values 10.0849 / 6.9217 / 1.9409, by hand calculation of the payoffs.
- Corrected my own understanding: step 3 compares two ways to compute the *variance*, not the mean.
