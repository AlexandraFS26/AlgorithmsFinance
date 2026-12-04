# Class 6 progress

## Working scope

- Work only in `Submissions/HardiKhushi/Class6/`, on `class6/hardi-khushi`.
- Explain each step, implement and check it, then wait for the user's yes
  before committing that step. No push is authorized.
- The separate working copy preserves the original Assignment1 merge.
- Standard library only; retain both required pricing algorithms. Keep
  generation separate, precompute fixed terms, and use one pass over draws.

## Step 1: tests before implementation (4 December 2026)

- Added `data_generator.py` for random draw generation, `pricing.py` for the
  two pricers and Black-Scholes, and `test_pricing.py` for independent checks.
- Function bodies deliberately raise `NotImplementedError`; calculations are
  unfinished. Both versions will face the same fixed expected answers.
- Tests cover the slide trace, seven zero draws, strike 10**9, too few draws,
  nonpositive inputs, valid zero/negative interest rates, generator inputs,
  Black-Scholes, inverse-normal quantiles and zero rejection, seeded
  reproducibility, distribution and
  200-seed interval coverage. Tolerances are fixed before implementation.
- `PROGRESS.md` and `AI_USAGE.md` provide the progress and AI records required
  by the existing HardiKhushi working agreement, scoped to this assignment.
- Check: `python3 -B -m unittest -v` discovered 12 test methods and reported
  38 errors across their cases, all `NotImplementedError` from the deliberate
  placeholders. No import errors, syntax errors or assertion failures occurred.
  This is the intended tests-first failure; it is not a passing implementation.
  No benchmark or result CSV exists yet.
- Verification: Python syntax and Git whitespace checks passed. The clean
  working copy has exactly five new Class6 files and no generated subfolders.
  The original merge head and tracked-change counts, including six conflicts,
  are unchanged.
- Checkpoint approval (4 December 2026): the user reviewed Step 1 and explicitly
  authorized its local commit. The checkpoint includes only these five Class6
  files; no implementation, benchmark or upload is part of this batch.
- Next: after the approved Step 1 commit, implement the random
  generator, Black-Scholes and sums pricer. Welford remains a later revision.

## Editor visibility (4 December 2026)

- Copied the five Step 1 files from commit `066b4b0` into the original
  repository's previously empty Class6 folder so they appear in the user's
  existing editor. The Python files are byte-for-byte identical to the commit.
- This folder is a visibility copy. The authoritative Class6 branch and future
  commits remain in the separate `work/class6-checkout` working copy described
  in chat. The original checkout still has its earlier Assignment1 merge.
- No merge resolution, staging, branch switch, implementation or new commit
  was performed. Keep future approved Class6 changes synchronized here.

## Step 2: original sums pricer (4 December 2026)

- The user authorized moving to this implementation step and approved its
  local checkpoint commit on 4 December 2026. Scope: the two implementation
  files and the progress/AI records; Welford and benchmarks remain deferred.
- Implemented `normal_draws` with a local seeded RNG, inverse-normal CDF,
  rejection of a zero uniform, and exactly m yielded draws. Bound the uniform
  and inverse-CDF functions once per generator.
- Implemented `black_scholes_call` and `price_call_mc_sums`. The pricer computes
  drift, volatility scale and discount once, then accumulates discounted
  payoffs and their squares in one pass. Cost is O(m) time, O(1) extra space.
- Input checks follow the specified positive parameters and minimum draw
  count; zero and negative interest rates remain valid. No new files, helper
  functions, options or dependencies were added. Test code is unchanged.
- All 12 test methods pass when selecting the completed sums pricer, including
  the 200-seed coverage and 100,000-draw distribution checks. Reproduce from
  this folder with:

  ```sh
  python3 -B -c "import unittest, test_pricing as t; t.PRICERS = (t.price_call_mc_sums,); unittest.main(module=t, verbosity=2)"
  ```

- The unchanged full-suite command still reports 18 errors, all from the
  deliberately deferred `price_call_mc` Welford placeholder. No assertion
  failures occurred. Both the expected values and tolerances remain unchanged.
- Results: Black-Scholes 9.925053717274437; five-draw estimate
  10.084944717243623 and SE 6.921700601338105; seven-zero estimate
  1.9409234154432045 and SE 0.0.
- Observed the intended rounding issue: the seven-identical-payoff variance
  numerator was -3.552713678800501e-15. Clamping it to zero prevents an invalid
  square root; Welford will address the underlying cancellation in Step 3.
- Verification passed: Python syntax, Git whitespace checks, unchanged test
  source, exact synchronization of both Class6 copies, and scope restricted to
  four existing files. No files or folders were added and nothing was staged.
  The original Git index, branch head and merge files are byte-for-byte unchanged.
- Next: add Welford and rerun the same tests against both completed
  implementations. Step 3 will require its own review and commit approval.

## Step 3: Welford revision (4 December 2026)

- Step 2 was committed as `9db39bd`. The user authorized Step 3 and approved
  its local checkpoint commit on 4 December 2026. Scope: the Welford
  implementation, stability test, and progress/AI records.
- Implemented `price_call_mc` using Welford's running mean and M2 update.
  The M2 update uses the new mean, and standard error is
  sqrt(M2 / (m * (m - 1))). Fixed pricing terms remain outside the loop.
  Both pricers use O(m) time and O(1) extra space.
- Preserved the original sums implementation, Black-Scholes function, draw
  generator, and all 12 original test methods and their tolerances.
- Added one focused Welford stability test: three large, nearly equal
  payoffs, with independent price and standard-error references calculated
  using 60-digit Decimal arithmetic. Confirmed that the new test failed at
  the placeholder before implementing the revision.
- Ran `python3 -B -m unittest -v`: all 13 test methods passed. The common
  original tests exercise both algorithms, including distribution and
  coverage checks. There are no remaining pricing placeholders.
- Stability example: S0=100000000, K=1, r=0.5, sigma=1, T=1 and
  draws=(-1e-8, 0, 1e-8). Reference SE 0.3501806396568502;
  Welford SE 0.3501806402635007; sums SE 0.5773502691896257.
  The new regression checks Welford because resolving this cancellation is
  the purpose of the revision; the original sums version is kept unchanged.
- The five-draw Welford estimate is 10.084944717243625 with SE
  6.921700601338105, matching the original expected answers.
- Verification passed: Python syntax, Git whitespace checks, original
  algorithm and test preservation, exact synchronization of both copies,
  and scope restricted to four existing Class6 files. No files, folders,
  dependencies or benchmark results were added; nothing was staged.
  The original Git index, branch head and merge files remain byte-for-byte
  unchanged. Step 3 was reviewed and approved for a local checkpoint.
- Next: implement the midpoint grid and compare its errors with seed-42
  random draws. Step 4 will receive its own review and commit approval.

## Step 4: midpoint grid comparison (4 December 2026)

- Step 3 was committed as `1fee1ac`. The user reviewed Step 4 and explicitly
  approved its local commit on 4 December 2026, before starting Step 5.
  Work remains scoped to Class6.
- Added `grid_draws(m)`: yields inverse-normal quantiles at (i - 0.5) / m,
  for i=1,...,m. These midpoints avoid the undefined endpoint quantiles.
- Added one grid test with known normal quantiles for four midpoints and
  the single-midpoint boundary. It failed at the placeholder before the
  implementation. All 13 earlier tests and their tolerances are preserved;
  the complete `python3 -B -m unittest -v` run passes all 14 tests.
- Added only the required Class6 `benchmark.py` and `results/results.csv`.
  The script writes CSV to standard output; run from Class6 with
  `python3 -B benchmark.py > results/results.csv` when intentionally
  regenerating the output. The saved CSV was created without overwriting
  prior results and contains 10 actual accuracy rows, one per sampling
  method and required sample size. Runtime fields are blank, not measured.
- Both sampling methods use the unchanged Welford pricer. CSV version
  `Welford` means random inverse-CDF draws, seed 42; `grid` means midpoint
  draws processed by Welford, with seed blank. The extra `absolute_error`
  column records abs(estimate - 9.9251), as requested by the slides.

### Measured errors against the slide's rounded reference 9.9251

| m | Random error (seed 42) | Grid error |
| ---: | ---: | ---: |
| 10 | 3.4059578148443554 | 0.42833653632414936 |
| 100 | 0.020955135923649948 | 0.03745734156281344 |
| 1,000 | 0.7092485985592436 | 0.0036641578570044686 |
| 10,000 | 0.01570746755538366 | 0.00040261727856183427 |
| 100,000 | 0.026390413952697145 | 0.00008181975940857455 |

- For E_m approximately proportional to m**(-p), estimate
  p = log(E_m / E_(10m)) / log(10). The four grid exponents are
  1.0582, 1.0096, 0.9591 and 0.6920; the random exponents are
  2.2109, -1.5295, 1.6547 and -0.2253. Negative values mean the realized
  error increased, not that the implementation must be wrong.
- Across the full factor of 10,000 in m, the endpoint exponents are
  p=0.9297 for grid and p=0.5277 for random. The grid converges faster over
  this range, but random happens to be closer at m=100. One random seed
  does not establish a general convergence law. The rounded reference is
  about 0.0000462827 above the full Black-Scholes value, affecting the
  smallest observed grid errors and their estimated rates.

### Grid questions

- The reported grid SE is sample payoff deviation divided by sqrt(m).
  Its usual independent-random-sampling justification does not apply to a
  deterministic grid. It is not a valid quadrature error estimate or a
  justification for nominal 95 percent confidence intervals.
- A seed has no effect: `grid_draws` has no random state or seed argument.
  At m=1000 the repeated interval is [9.028863055726031,
  10.81400862855996]. It contains 9.9251, so repeating it 200 times gives
  200 containments. These are identical intervals, not a coverage experiment.
- A monthly path has 12 dimensions; 10 values per dimension require
  10**12 = 1,000,000,000,000 Cartesian-grid points. A one-dimensional grid
  can work very well here, but full grids grow exponentially in dimension.
  Quasi-Monte Carlo uses low-discrepancy point sets without enumerating
  every Cartesian combination; its benefit still depends on the integrand
  and effective dimension. Implementing QMC is not required by this lab.
- Verification passed: syntax, whitespace, preservation of all 13 earlier
  tests, unchanged pricing and random generation, 10 valid CSV rows, exact
  synchronization of both copies, and scope restricted to four modified
  files plus the required script and CSV. Only the required results folder
  was added. Nothing was staged or committed. The original Git index,
  branch head and merge files remain byte-for-byte unchanged.
- Next: extend the same benchmark script for the required local runtime
  and accuracy measurements of both pricers. Step 5 needs its own review
  and commit approval.
