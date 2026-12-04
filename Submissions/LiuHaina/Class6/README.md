# Class 6: European call Monte Carlo lab

Run inside this directory, using Python 3 and only its standard library:

```sh
python3 -B -m unittest -v test_lab
python3 -B benchmark.py
```

`draws.py` generates inverse-normal random draws and midpoint grid draws.
`pricing.py` retains the sums baseline and the Welford revision (`price_call_mc`).
Both consume any iterable once, infer its length, and use constant workspace.
Parameters throughout are S0=K=100, r=0.04, sigma=0.20, T=1.

## Tests and revision

Tests were written first: the initial run failed because implementation modules
were absent. After implementing sums, all nine tests passed. Welford then replaced
the default estimator; the same nine tests passed unchanged; they also passed after the performance changes below.
Expected hand-trace values and statistical tolerances were not adjusted to fit code.

For Z=(0.5,-1,1.5,0,-0.5), the discounted payoffs are
(12.2497628523,0,36.2340373185,1.9409234154,0); mean=10.0849447172 and
SE=6.9217006013. Seven zero draws give mean=1.9409234154 and SE=0;
with K=109 the same zero draws give zero payoffs.
Both versions cover 9.9251 in 188/200 intervals for m=1000, seeds 1..200,
within the required 184..196 range. Normal-distribution checks use five
asymptotic standard errors for the mean, sample variance and share below 1.96.

Revision: Welford updates the mean and squared deviations online, avoiding
subtraction of large nearly equal sums. It improves stability, not speed.
The constant-payoff test exposed a tiny positive sums variance from rounding;
residuals within eight floating-point spacings are treated as zero. The baseline
still suffers cancellation for very small genuine variance; Welford is preferred.

Both versions precompute constants and use the identical payoff expression:
`x=log(S0/K)+(r-sigma*sigma/2)*T+sigma*sqrt(T)*z`,
`Y=K*exp(-r*T)*expm1(x)` when x>0, otherwise zero.
This is algebraically the discounted call payoff, is accurate near the strike,
and avoids exponentials for out-of-money paths. Zero payoffs still count as paths.

## Raw measurements and runtime

`results.csv` contains 137 rows: 15 size/version combinations, three repeats,
three timing phases, plus two separate memory observations. Grid uses Welford
unchanged and has no seed; random experiments use seed 42. Each estimate receives
a pre-generated list. Warm-up, garbage collection, printing, file writing and
list destruction are outside the measured intervals. Generation is timed
separately, and total is the actual generation-plus-estimation interval.
All three repeats are retained; the following values are medians, in seconds.
Component medians need not sum to the median total.

| Version | m | Generation | Estimation | Total |
|---|---:|---:|---:|---:|
| sums | 1,000 | 0.000137 | 0.000082 | 0.000219 |
| sums | 10,000 | 0.001297 | 0.000826 | 0.002189 |
| sums | 100,000 | 0.013782 | 0.007621 | 0.021403 |
| sums | 1,000,000 | 0.130069 | 0.077455 | 0.207524 |
| Welford | 1,000 | 0.000128 | 0.000086 | 0.000214 |
| Welford | 10,000 | 0.001215 | 0.000874 | 0.002089 |
| Welford | 100,000 | 0.012556 | 0.008796 | 0.021388 |
| Welford | 1,000,000 | 0.128328 | 0.089295 | 0.217659 |

Welford estimation takes about 86..89 ns/path, consistent with linear time.
Sums takes about 77 ns/path at one million paths; Welford is about 15% slower
there. The small-run differences include timer, interpreter and scheduling noise.
Results are local measurements, not a claim of globally optimal performance.
Environment: Python 3.13.0, macOS 15.7.3, arm64; measured 2026-12-04.

A separate cProfile run of Welford on one million pre-generated draws took
0.148 seconds under instrumentation: 0.118 seconds in the estimator body and
0.030 seconds in 540,054 expm1 calls. These instrumented times are excluded from
the CSV runtime experiment. Reproduce the profiling check with:

```sh
python3 -B -c 'import cProfile; from draws import normal_draws; from pricing import price_call_mc; z=list(normal_draws(1000000,42)); cProfile.runctx("price_call_mc(100,100,.04,.2,1,z)",globals(),locals(),sort="tottime")'
```

Separate tracemalloc runs at one million paths measured peak traced Python
allocations of 3,976 bytes streaming versus 32,452,352 bytes (30.95 MiB) stored.
List construction is inside tracing; no timing is reported for traced runs.
These are traced allocations, not process RSS. Streaming preserves O(1) workspace;
the benchmark list requires O(m) storage.

## Grid and accuracy answers

Errors below use the required rounded target 9.9251. Reported grid SE is the
unchanged estimator output, not uncertainty from independent random sampling.

| m | Random estimate | Random absolute error | Random SE | Grid estimate | Grid absolute error | Grid reported SE |
|---:|---:|---:|---:|---:|---:|---:|
| 10 | 6.51914219 | 3.40595781 | 3.14037879 | 9.49676346 | 0.42833654 | 4.32543081 |
| 100 | 9.90414486 | 0.02095514 | 1.57354003 | 9.88764266 | 0.03745734 | 1.42944550 |
| 1,000 | 10.63434860 | 0.70924860 | 0.48991728 | 9.92143584 | 0.00366416 | 0.45539428 |
| 10,000 | 9.90939253 | 0.01570747 | 0.14414227 | 9.92469738 | 0.00040262 | 0.14416172 |
| 100,000 | 9.95149041 | 0.02639041 | 0.04567727 | 9.92501818 | 0.00008182 | 0.04559434 |

1. Grid points are deterministic inverse-CDF midpoints, so the IID sample SE
   does not provide a Monte Carlo confidence interval. There is no grid seed.
   Repeating the m=1000 grid coverage test gives 200/200 identical containing
   intervals, not evidence for 95% coverage.
2. Grid empirical orders log10(error(m)/error(10m)) against 9.9251 are
   approximately 1.06, 1.01, 0.96, 0.69. The exact Black-Scholes price is
   9.925053717274437; its 0.00004628 rounding offset explains the last slowdown.
   Against this precise reference the orders are approximately 1.06, 1.01,
   1.01, 1.00. Both reference errors are explicitly retained in the CSV.
3. Random absolute errors are not monotone for this single seed. Sampling SE
   scales approximately as m^(-1/2), rather than the observed one-dimensional
   grid error near m^(-1). At one million random paths, estimate=9.914382975,
   SE=0.014401734 and sqrt(m)*SE=14.401734, close to the payoff standard
   deviation of about 14.4185. All sizes retain sqrt(m)*SE in the CSV.
4. Twelve monthly dimensions with ten values each require 10^12 tensor-grid
   points: the curse of dimensionality. Quasi-Monte Carlo uses low-discrepancy
   points without enumerating the full tensor product; randomized QMC replicates
   can support uncertainty estimation, unlike this single deterministic grid.

## Measured optimization comparison

Candidates were checked with the original tests before adoption. An additional
100 parameter sets (including negative rates and varied moneyness) agreed with
independent explicit discounted-payoff mean/stdev calculations. Constant and
mixed zero/nonzero traces also agreed with the original code.

A fresh confirmation used the same pre-generated million draws (seed 42), warm-up,
15 repeats, shuffled execution order and garbage collection outside timers.
The comparison is estimator-only; it does not claim an equal end-to-end speedup.

| Kernel | Original median seconds | Optimized median seconds | Time reduction |
|---|---:|---:|---:|
| sums | 0.078026 | 0.075358 | 3.4% |
| Welford | 0.099908 | 0.088774 | 11.1% |

Accepted: use a float threshold (x>0.0), and specialize Welford's zero-payoff
branch. With y=0, delta=-old_mean, so M += delta*(y-new_mean) becomes
M -= delta*new_mean. The algorithm, integer path count and sample SE are retained.
The normal generator was left unchanged.

Rejected: enumerate counting and explicit branching alone did not consistently
help; a nested uniform-filter generator was slower. Float-only counting was
faster but loses exact count increments above 2^53. Generator condition changes
showed less than 1% improvement or regressed, too little to justify adoption.
In a separate 15-repeat candidate screen, using float thresholds alone reduced
Welford median from 0.098809 to 0.094641 seconds; the zero-payoff specialization
reduced it further to 0.087911 seconds. The confirmation above used a fresh run.
Formal three-repeat experiments and profiling were rerun after adoption; the
137 CSV rows and main tables above describe the current code.

All 15 confirmation repeats are retained below in milliseconds, rounded to six
decimal places. OS interruptions remain in the data; none were discarded.

| Repeat | sums original | sums optimized | Welford original | Welford optimized |
|---:|---:|---:|---:|---:|
| 1 | 79.773416 | 75.133500 | 99.095125 | 91.858291 |
| 2 | 118.433042 | 78.721292 | 103.346209 | 89.486791 |
| 3 | 79.982875 | 75.669167 | 107.493042 | 92.307250 |
| 4 | 90.511583 | 76.001875 | 101.579292 | 88.885833 |
| 5 | 77.723417 | 75.683583 | 99.712792 | 90.988375 |
| 6 | 78.224209 | 82.693542 | 99.432291 | 88.082250 |
| 7 | 78.137208 | 75.358083 | 100.648750 | 88.654292 |
| 8 | 78.026209 | 74.591791 | 99.763792 | 90.354333 |
| 9 | 77.444542 | 74.334291 | 99.907834 | 88.300250 |
| 10 | 77.559458 | 74.313208 | 99.953291 | 88.281792 |
| 11 | 77.639875 | 74.408333 | 98.686042 | 87.944500 |
| 12 | 78.367042 | 76.229542 | 102.067708 | 88.208500 |
| 13 | 77.825292 | 74.342875 | 99.281833 | 93.108209 |
| 14 | 77.964458 | 75.415542 | 116.428208 | 87.864958 |
| 15 | 77.646125 | 74.712625 | 99.303167 | 88.774292 |

## AI use and submission

AI assisted requirement extraction, test writing, implementation and experiments.
Accepted suggestions: independent hand checks, unchanged shared tests, separated
timing phases, local function bindings, precomputed constants, expm1, streaming,
and the measured float-threshold/zero-payoff optimizations above.
Corrected suggestion: clamping only negative variance did not handle the observed
tiny positive constant-payoff residual; the sums roundoff guard handles both signs.
Rejected approaches: non-standard-library accelerators, replacing Welford with a
faster different algorithm, dashboards, and interpreting grid SE as IID uncertainty.
The submitter must review and be able to explain every submitted line.

Submit only this Class6 directory through a PR to cogeorg/AlgorithmsFinance.
No files were staged, committed or pushed by the assistant. After your own commit,
record `git rev-parse HEAD` in the PR description. The slides specify submission
by the end of class; completing local files does not establish timely submission.
