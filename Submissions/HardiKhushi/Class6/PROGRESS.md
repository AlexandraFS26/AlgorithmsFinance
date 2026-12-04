# Class 6 progress

## Working scope

- Work only in `Submissions/HardiKhushi/Class6/`, on the clean submission
  branch `class6/submission-hardi-khushi`. The original development branch
  `class6/hardi-khushi` is preserved; see Step 6 for the replayed commit IDs.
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

## Step 5: local runtime and accuracy benchmark (4 December 2026)

- Step 4 was committed as `5163434`. The user reviewed Step 5 and approved
  its local checkpoint commit on 4 December 2026. Scope: the benchmark,
  expanded raw CSV, and progress/AI records.
- Extended only the existing benchmark script, raw CSV and required records.
  Pricing, draw generation and all 14 tests are unchanged. No new files,
  folders, helper functions, dependencies or command-line options were added.
- For m=1000, 10000, 100000 and 1000000, seed 42, warmed generation and both
  pricers with a full-size list before measuring three repeats. Every repeat
  times list materialization once with perf_counter, then times sums and
  Welford on that same list. Fixed functions and inputs remain identical.
- Previous lists are released outside the timers. Tests, printing, CSV output
  and memory tracing are excluded. The script emits raw CSV on stdout and
  median summaries on stderr; its existing run command still applies.
- Total is explicitly generation_seconds + estimation_seconds for each
  repeat, not a separately measured end-to-end operation. The reported
  total median is the median of those three sums, which can differ from
  adding the generation median and estimation median.
- Generation is measured once per repeat and shared by both versions;
  the duplicated generation rows identify this common cost, not independent
  generation measurements. Accuracy fields in every phase describe that
  repeat's associated pricing output.
- The CSV now has 82 raw rows: the original 10 accuracy cases, preserving
  all their previous values, plus 2 versions * 4 sizes * 3 repeats *
  3 phases = 72 actual timing records. Added scaled_standard_error =
  sqrt(m) * standard_error; retained every raw repeat, not only medians.

### Median runtime results

| m | Version | Generation (s) | Estimation (s) | Total (s) | Estimation ns/path |
| ---: | :--- | ---: | ---: | ---: | ---: |
| 1,000 | sums | 6.32500742e-05 | 6.65839761e-05 | 0.00012983405 | 66.5840 |
| 1,000 | Welford | 6.32500742e-05 | 8.09158664e-05 | 0.000144290971 | 80.9159 |
| 10,000 | sums | 0.000554708065 | 0.000651916955 | 0.00120450021 | 65.1917 |
| 10,000 | Welford | 0.000554708065 | 0.000806999858 | 0.00136641576 | 80.7000 |
| 100,000 | sums | 0.00563983317 | 0.00659674988 | 0.0122281248 | 65.9675 |
| 100,000 | Welford | 0.00563983317 | 0.00825229194 | 0.0139904169 | 82.5229 |
| 1,000,000 | sums | 0.0577405409 | 0.0673858339 | 0.125128167 | 67.3858 |
| 1,000,000 | Welford | 0.0577405409 | 0.083418875 | 0.141066916 | 83.4189 |

- Estimation cost per path is roughly constant (about 65-67 ns for sums,
  81-83 ns for Welford), consistent with linear cost in m on this machine.
  At one million draws Welford took about 24 percent more estimation time;
  its benefit is numerical stability, as demonstrated by the Step 3 test.

### Accuracy results (Welford; both versions agree to floating-point precision)

| m | Estimate | Standard error | Absolute error vs 9.9251 | sqrt(m) * SE |
| ---: | ---: | ---: | ---: | ---: |
| 1,000 | 10.6343485986 | 0.489917283862 | 0.709248598559 | 15.4925448209 |
| 10,000 | 9.90939253244 | 0.144142273117 | 0.0157074675554 | 14.4142273117 |
| 100,000 | 9.95149041395 | 0.0456772710369 | 0.0263904139527 | 14.4444213777 |
| 1,000,000 | 9.91438297496 | 0.014401733647 | 0.0107170250352 | 14.401733647 |

- At m=1000000, sqrt(m) * SE is 14.401733646959794 for Welford, close to
  the expected 14.4. Each version's estimates and errors for every repeat
  remain in the raw CSV. A single seed's realized error need not decrease
  monotonically as m grows.
- Run recorded at 2026-12-04T16:52:08+01:00 (Europe/Berlin), using Python
  3.14.7 on macOS-26.6.2-arm64-arm-64bit-Mach-O. Algorithms and draw generators
  match committed Step 4 code; measurement code and raw output are identified
  by their SHA-256 digests below.
- Benchmark SHA-256: `8ad1f9d0da87e5ea826c4df015315706912914e239bf286800bc5ceb73561c77`.
- Raw CSV SHA-256: `08635f0dfb421b26a6c215c3ebd57f3b5125c7f54448b15b661c8e0b4d5beb8f`.
- All 14 tests passed with `python3 -B -m unittest -v`. Verified 82 rows,
  all required timing cases and three repeats, positive finite durations,
  per-repeat totals, identical shared generation costs, preserved accuracy
  values, and all eight reported median summaries against the raw samples.
- Optional tracemalloc measurements are omitted to keep the required code
  minimal. The pricers use constant extra state; the required pre-generated
  timing lists themselves use O(m) space. No memory measurements are claimed.
- Final verification passed: syntax, whitespace, unchanged pricing,
  generation and tests, preserved accuracy values, 82 raw rows, provenance
  hashes, and exact synchronization of both copies. Only four existing
  Class6 files are modified; no new files, folders or staged changes.
  The original Git index, branch head and merge files remain byte-for-byte
  unchanged. Step 5 was reviewed and approved for a local checkpoint.
  No upload is authorized.
- Next: perform the final submission review and record the commit
  identifier. Publication needs separate authorization.

## Step 6: final submission review (4 December 2026)

- The user authorized final review. Found a submission-scope issue: the
  original Class6 branch was based on earlier Assignment1 work, so a PR
  against course main would include 97 unrelated paths in addition to
  Class6. Comparing only to the development branch's starting commit had
  missed this inherited scope; no unrelated files were edited for Class6.
- The user explicitly approved preserving the original branch and replaying
  the five approved Class6 commits on a clean course base. Fetched public
  origin/main, which is 7b29cc693ab09698ad04584219d84b00f063fce6, and created
  `class6/submission-hardi-khushi` in the same separate working copy.
- The old branch remains at b2bd68a. Replayed all five commits with their
  original IDs recorded in the new commit messages. No approved code or
  result content changed during the replay.

| Step | Original commit | Clean-branch commit |
| --- | --- | --- |
| 1: tests first | 066b4b0 | af5402f |
| 2: original sums pricer | 9db39bd | e04fd2b |
| 3: Welford revision | 1fee1ac | 261e3f0 |
| 4: grid comparison | 5163434 | 8635e65 |
| 5: timing and accuracy | b2bd68a | ef872a4 |

- Reviewed implementation/results checkpoint:
  `ef872a442072a6dc26b3a81267086fc93836e97a`.
- Rechecked the assignment: both generators, both pricers, Black-Scholes,
  tests, all required sample sizes, seed 42, shared pre-generated lists,
  warm-ups, three repeats, phase costs, medians, grid answers and AI record
  are present. Only Python's standard library is used; no placeholders or
  extra algorithm options remain. Optional memory tracing was not performed.
- Ran `python3 -B -m unittest -v` on the clean branch: all 14 tests passed.
  Audited all 82 saved rows for finite values, required cases/repeats,
  consistent totals and derived errors, common generation costs and matching
  provenance hashes. Did not rerun or overwrite the recorded measurements.
- Confirmed the replayed Class6 tree exactly matches the approved original
  branch and that the prospective PR initially contained only its seven
  Class6 files, with no inherited Assignment1 or audit changes.
- Added one short README to supply the required run instructions, grid
  answers and AI-record link in one place. Final-review edits are limited
  to that README and the existing progress/AI records; code, tests, benchmark
  and raw results remain unchanged.
- Final verification passed: syntax, whitespace, standard-library imports,
  no remaining placeholders, preserved code/tests/results, exact editor
  synchronization, and a final prospective PR scope of eight files entirely
  within Class6. Only README plus the two existing records are modified or
  new for Step 6; nothing is staged. The original Git index, branch head and
  merge files remain byte-for-byte unchanged. The user approved the final
  Step 6 documentation checkpoint on 4 December 2026. Upload remains
  outside this approval.
- Next: record the final local checkpoint identifier and obtain separate
  approval for publishing the branch and PR.
