# Class 6 Call option pricing

This lab prices a European call using Monte Carlo and checks it against
Black-Scholes. The running case is `S0=100`, `K=100`, `r=0.04`, `sigma=0.20`,
`T=1` year. The Black-Scholes price is approximately `9.9250537173`; the lab's
rounded reference is `9.9251`.

## Run

Use Python 3.10 or newer; only the standard library is needed. From this folder:

```powershell
python -B -m unittest discover -v
python -B compare_errors.py
python -B benchmark.py
```

All 28 tests pass. Before rerunning the benchmark, rename or move
`data/benchmark_raw.csv`; the script refuses to overwrite an existing run.
The grid-comparison script regenerates `data/grid_comparison.csv`.

## Implementation and tests

`draws.py` keeps synthetic data generation separate from pricing. Random draws
use a private `random.Random(seed)` and inverse normal CDF; a zero uniform is
redrawn. Grid draws use `Phi^-1((i-0.5)/m)` for `i=1,...,m`.

`pricing.py` preserves `price_call_mc`, the original two-sum estimator, and adds
`price_call_mc_welford`. Welford updates the mean and squared deviations without
subtracting nearly equal large sums, improving numerical stability. Both pricers
use one pass and constant extra memory; neither stores the supplied draws.
`black_scholes_call` supplies the closed-form reference.

The original test files and expected answers are unchanged. `test_revision.py`
reuses the same pricing tests for Welford and adds a constant-sample stability
check. Independent expected values and arithmetic are in
[data/hand_checks.txt](data/hand_checks.txt). Tests also cover seeded draws,
normal-distribution checks, invalid inputs, and confidence-interval coverage.

## Grid findings

`data/grid_comparison.csv` compares seed-42 random draws with the midpoint grid
at `m=10,100,1000,10000,100000`, using the same Welford pricer. It records estimates,
reported standard errors, and absolute errors against both reference prices.

Across those endpoints, grid error falls from `0.428337` to `0.000081820`
against `9.9251`, an observed rate near `m^-0.93`. Against full-precision
Black-Scholes, the rate is near `m^-1.02`. Rates use
`log(error_first/error_last)/log(m_last/m_first)`. Reference rounding affects the
smallest errors. The single random sequence is not monotonic; it cannot establish
an empirical convergence rate. Ordinary Monte Carlo standard error scales as
`m^-0.5` under independent sampling.

The deterministic grid has no seed. Its reported standard error describes payoff
dispersion divided by `sqrt(m)`, not uncertainty from independent simulations.
Repeating the grid at `m=1000` gives the same interval every time: all 200 intervals
contain the reference, which is not evidence of 95% coverage.

A monthly path needs 12 coordinates. Ten grid values per coordinate require
`10^12` Cartesian points. Quasi-Monte Carlo spreads points without constructing
that full Cartesian grid; its benefit depends on dimension and the integrand,
so this one-dimensional result is not a universal advantage over random draws.

## Local benchmark

`benchmark.py` uses seed 42 and `m=1000,10000,100000,1000000`. The random versions
receive identical generated values. Each configuration has one warm-up and three
measured repeats using `time.perf_counter`. Generation materializes a list;
estimation uses that pre-generated list; total independently times a fresh list
and pricing. Tests, printing, file writing, and list cleanup are outside timing.

`data/benchmark_raw.csv` contains all 144 phase records, including warm-ups marked
`repeat=0`. Printed medians use repeats 1-3 only. The CSV includes accuracy,
standard errors, `sqrt(m)*standard_error`, and seconds per draw. Blank accuracy
fields on generation rows mean no pricing occurred in that phase.

On Python 3.14.5 and Windows 11, median total times at one million draws were
`0.363992 s` for sums, `0.395358 s` for Welford, and `0.361318 s` for the grid.
The numerical-stability revision did not improve runtime at that size. The random
standard error was approximately `0.01440`, with `sqrt(m)*SE` approximately
`14.40`, consistent with the lab's scale. Timings depend on the machine and load.

The optional streamed-versus-stored `tracemalloc` measurement was not performed.
From this folder, identify the submission commit with `git log -1 --format=%H -- .`.

## AI use and references

Accepted AI assistance: test drafting, the separate draw generator, both pricers,
Welford revision, midpoint grid, comparison and benchmark scripts, CSV verification,
and documentation. Lab expectations were retained; both original test-file hashes
were checked after revision. No algorithm suggestions were explicitly corrected
or rejected during this session. Every submitted line remains the student's
responsibility to understand.

References: [Class 6 lab](data/AlgorithmsFinance_Slides6-Lab.pdf) and
[Class 6 slides](data/AlgorithmsFinance_Slides6.pdf).
