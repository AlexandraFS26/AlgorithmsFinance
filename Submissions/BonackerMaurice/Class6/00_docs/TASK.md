# Class 6 Lab: PriceCallMC on synthetic draws (lab slides, verbatim text)

## Steps to keep in mind
1. Tests and synthetic data first: expected results by hand; a seeded normal-draw generator kept separate from the estimator. 15 min
2. Implement PriceCallMC and the Black–Scholes price as the known answer. Run every test. 12 min
3. Revise once. Keep both versions; rerun the unchanged tests. 8 min
4. Replace random draws by a grid and compare the errors. 15 min
5. Benchmark locally: runtime and accuracy as m grows. 15 min
6. Submit code and results. 10 min

Individual work, about 1 hour 15 minutes ending with the class; no peer review. Emphasis is on minimal, functioning code; documentation is optional. Report unfinished parts as unfinished; never invent results.

## Task and interface
Running case: S0 = K = 100, r = 4%, σ = 20%, T = 1; Black–Scholes C = 9.9251.
- normal_draws(m, seed): yields m draws by inversion, NormalDist().inv_cdf(u) with u from random.Random(seed). If u = 0, Φ⁻¹ is undefined: draw again.
- price_call_mc(S0, K, r, sigma, T, draws): accepts any iterable of floats and returns (estimate, standard_error); m is the number of draws. Tests can pass fixed Z. Raise an error if m < 2 or S0, K, σ, T ≤ 0.
- black_scholes_call(S0, K, r, sigma, T): the known answer, for checks.

Python standard library only.

## Tests and synthetic data first
Write these before implementing, with expected values found independently:
- The trace in the Class 6 slides: Z = (0.5, −1, 1.5, 0, −0.5) gives 10.0849 and standard error 6.9217, each within 10⁻⁴.
- Seven draws Z = 0: standard error 0 and estimate e^(−rT)(S0·e^((r−σ²/2)T) − K) = 1.9409.
- K = 10⁹: estimate 0. One draw or σ = 0: an error. Same seed, same result.
- normal_draws, 10⁵ draws: mean near 0, variance near 1, share below 1.96 near 0.975; justify each tolerance.
- Coverage: with m = 1,000 and seeds 1 to 200, count the 95% intervals that contain 9.9251. Expect between 184 and 196, not exactly 190.

Run the tests first and confirm that they fail.

## Implement, test, then revise
1. Implement with running sums s and s2, as in the PriceCallMC algorithm of Class 6. Trace the five draws by hand, then run every test. Rounding can make s2 − m·Ĉ² slightly negative: the seven-draw test shows why.
2. Revise: replace the two sums by Welford's update. For each draw Y: k ← k + 1, δ ← Y − Ȳ, Ȳ ← Ȳ + δ/k, M ← M + δ(Y − Ȳ); at the end Ĉ = Ȳ and σ̂²_Y = M/(m − 1).
3. Rerun the same tests on both versions. Add tests for new cases; never weaken an expected value to make a bug pass.

Note in a line or two what changed and why. If you used artificial intelligence (AI), record which suggestions you accepted, corrected or rejected.

## What if the draws come from a grid?
Replace the random u by an evenly spaced grid. Write grid_draws(m): yields Zᵢ = Φ⁻¹((i − 1/2)/m) for i = 1, …, m, and pass it to your unchanged pricer.
- For m ∈ {10, 10², 10³, 10⁴, 10⁵}, record |Ĉm − 9.9251| for grid and random draws (seed 42) and the reported standard error. Which error falls faster in m? Estimate the rate from a log–log plot or from ratios.
- Is the reported standard error still meaningful? What does a seed mean now, and what would the coverage test give?
- A monthly path needs 12 draws: a point in 12 dimensions. How many points does a grid with 10 values per dimension need? What does this say about when a grid beats random draws? Relate your answer to quasi-Monte Carlo from the class.

## Benchmark locally: runtime
On your own machine, with the same draws for both versions:
- m ∈ {10³, 10⁴, 10⁵, 10⁶}, seed 42.
- Time draw generation and estimation separately, and their total. For the estimation timing, pass a list of draws generated beforehand.
- Use time.perf_counter; warm up; repeat three times. Keep every repeat and report the median.
- Seconds per path should be roughly constant: the cost is Θ(m).
- Exclude tests, printing and file writing.

## Benchmark locally: accuracy and memory
- For each m, record Ĉm, its standard error, |Ĉm − 9.9251| and √m × standard error. The last should settle near σ_Y ≈ 14.4.
- Save the raw results in one comma-separated values (CSV) file: version (sums, Welford, grid), m, seed, repeat, phase, seconds, estimate, standard error.
- If time permits: at m = 10⁶, measure peak traced bytes with tracemalloc, passing the same draws as a generator (streamed) and as a list (stored).

## Minimal, functioning code
AI tools are allowed if recorded, but no AI slop: generated code or text you cannot explain. The emphasis is on the least code that runs and passes the tests.
- Minimal: random and grid draws, Black–Scholes check, pricer (two versions), tests and benchmark script; standard library only.
- Functioning: every test runs and passes, with independent expected values; input checks as specified, nothing more.
- Documentation is optional: short docstrings and comments that explain why, not what, are welcome but not graded. Spend the time on working code first.
- No bells and whistles: no unused functions or options, class hierarchies, configuration files, command-line frameworks, logging, progress bars or dashboards.

You must be able to explain every line you submit.

## Submit your code
Open a pull request to github.com/cogeorg/AlgorithmsFinance that adds Submissions/LastnameFirstname/Class6/:
- Random and grid draw generators, Black–Scholes check, both pricer versions, tests and benchmark script.
- The raw CSV file.
- Short notes (a few lines, in a README or as comments): how to run the tests, your answers to the grid questions, and your AI record. A fuller README is optional.

Submit by the end of the class and record the commit identifier. Do not modify course folders or other students' work.
