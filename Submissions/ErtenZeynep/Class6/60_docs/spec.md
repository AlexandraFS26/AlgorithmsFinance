# Class 6 Lab Specification

## Sources and scope
- Task source before the approved folder rename: `Submissions/ErtenZeynep/Assignment2/AlgorithmsFinance_Slides6-Lab.pdf`.
- Current task source: `Submissions/ErtenZeynep/Class6/AlgorithmsFinance_Slides6-Lab.pdf`.
- The source is paginated 1/9 through 9/9; citations below use those printed page numbers.
- No external data source is supplied; `data_path` is therefore `null`.
- All draws are synthetic and must be generated on demand (pages 2 and 5).
- Only the Python standard library may be used (page 2).

## Inputs and outputs
- `normal_draws(m, seed)` yields exactly `m` standard-normal draws by inverse CDF (page 2).
- Uniform values come from `random.Random(seed)` (page 2).
- If a uniform value is zero, it must be redrawn before applying `NormalDist().inv_cdf` (page 2).
- `grid_draws(m)` yields inverse-normal values at probabilities `(i - 1/2) / m` for `i = 1, ..., m` (page 5).
- `price_call_mc(S0, K, r, sigma, T, draws)` accepts any iterable of floats (page 2).
- The pricer returns `(estimate, standard_error)` (page 2).
- The draw count `m` is obtained from the iterable rather than passed separately (page 2).
- `black_scholes_call(S0, K, r, sigma, T)` returns the analytic call price used as a known answer (page 2).

## Pricing and validation rules
- For each draw `Z`, compute terminal price `S0 * exp((r - sigma**2 / 2) * T + sigma * sqrt(T) * Z)`.
- Discount the payoff `max(terminal_price - K, 0)` by `exp(-r * T)`.
- The estimate is the sample mean of discounted payoffs.
- The standard error uses the sample variance divided by `m`.
- Raise an error when fewer than two draws are supplied (page 2).
- Raise an error when any of `S0`, `K`, `sigma`, or `T` is non-positive (page 2).
- Preserve a running-sums baseline and a Welford revision as separate implementations (page 4).
- Clamp a tiny negative variance caused by rounding before taking its square root (page 4).
- Do not weaken existing expected values when adding tests (page 4).

## Independently checkable examples
- Running parameters are `S0 = K = 100`, `r = 0.04`, `sigma = 0.20`, and `T = 1` (page 2).
- The Black-Scholes reference for the running case is `9.9251` (page 2).
- Draws `(0.5, -1, 1.5, 0, -0.5)` must produce estimate `10.0849` and standard error `6.9217`, each within `1e-4` (page 3).
- Seven zero draws must produce standard error `0` and estimate `1.9409` (page 3).
- An extremely large strike `K = 10**9` must produce estimate `0` (page 3).
- The same seed must reproduce the same generated draws and result (page 3).

## Required tests and measurements
- For `10**5` normal draws, check mean near zero, variance near one, and share below `1.96` near `0.975`, with justified tolerances (page 3).
- For `m = 1,000` and seeds 1 through 200, between 184 and 196 confidence intervals must contain `9.9251` (page 3).
- Compare grid and seed-42 random errors and reported standard errors for `m = 10, 10**2, 10**3, 10**4, 10**5` (page 5).
- Estimate accuracy decay from log-log behavior or error ratios and answer the grid interpretation questions (page 5).
- Benchmark `m = 10**3, 10**4, 10**5, 10**6` using identical draws for both pricers (page 6).
- Time generation, estimation, and total separately with one warm-up and three `perf_counter` repeats; retain all repeats and report medians (page 6).
- Record estimate, standard error, absolute reference error, and `sqrt(m) * standard_error` (page 7).
- If time permits, measure peak traced bytes at `m = 10**6` for streamed and stored draws (page 7).

## Deliverables and assumptions
- Deliver random and grid generators, Black-Scholes check, both pricers, tests, and a benchmark script (pages 8-9).
- Deliver one raw CSV with columns `version,m,seed,repeat,phase,seconds,estimate,standard_error` (page 7).
- Deliver short run instructions, grid-question answers, and an AI-assistance record (page 9).
- No dashboard is required; the task explicitly asks for minimal functioning code (page 8).
- Assumption: the baseline public name is `price_call_mc`; the revision will use a distinct Welford-specific name because page 4 requires both versions but does not name the revision.
- Assumption: invalid task inputs raise `ValueError`; the task requires an error but does not prescribe its Python type.
- Ambiguity resolved by user: use `Submissions/ErtenZeynep/Class6/` rather than the original `Assignment2/` folder.

