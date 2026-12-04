# Class 6 AI record

- Assistance used so far: interpreting the slides, proposing the step order,
  setting up an isolated branch, and writing tests and function placeholders.
- Corrected: PDF text extraction showed `109`; visual inspection established
  that the required large strike is `10**9` (one billion).
- Accepted in the current draft: fixed expected values, statistically justified
  distribution tolerances, generator-input and zero-uniform checks, and testing
  that zero or negative interest rates remain valid under the stated interface.
- The coverage range is the slide's statistical check, not a reason to change
  seeds, expected values or tolerances until a test passes.
- The user explicitly approved the Step 1 local commit on 4 December 2026.
  This checkpoint contains tests, placeholders and records only; no pricing
  implementation, benchmark results or upload.

## Step 2 assistance

- Implemented the prescribed inverse-CDF generator, Black-Scholes formula,
  and original sums estimator. Efficiency changes in this draft are limited
  to one-pass accumulation, precomputed fixed terms and bound generator calls.
- Kept the Step 1 tests and tolerances unchanged. Selected only the sums
  implementation for the completed-version check and also ran the unchanged
  full suite to verify that remaining errors belong solely to the deferred
  Welford placeholder.
- Confirmed the identical-payoff cancellation case numerically and added the
  zero clamp described by the slides. This guard does not remove the sums
  method's general cancellation limitation; Welford is the required revision.
- The user approved the Step 2 local checkpoint commit on 4 December 2026.
  No benchmark measurements or upload are included.

## Step 3 assistance

- Implemented the prescribed Welford update, keeping the original sums
  implementation unchanged. The update order and final sample-size factors
  follow the lab formula; no per-draw helper calls or stored draw list were
  introduced.
- Added one numerical-stability regression with independently derived
  60-digit Decimal reference values. All original tests and tolerances were
  preserved. All 13 tests pass, including the new regression.
- The sums stress-case error can remain large even when its variance is
  positive; the earlier negative-to-zero clamp does not solve this issue.
  Welford produced the accurate standard error for the demonstrated case.
- The user approved the Step 3 local checkpoint commit on 4 December 2026.
  No benchmark measurements or upload are included.

## Step 4 assistance

- Added the specified midpoint inverse-normal generator, one focused test,
  and the required comparison script and raw CSV. Kept pricing unchanged
  and used Welford for both sampling methods so the comparison concerns
  sampling rather than variance algorithms.
- Used error ratios instead of a plot to keep the submission within the
  standard library. Recorded actual non-monotone random errors, the m=100
  exception, and the rounded-reference limitation without changing seed 42.
- Clarified that the deterministic grid's reported SE is not a valid
  integration-error estimate; repeating its interval does not measure
  confidence-interval coverage. Explained the 12-dimensional grid size
  and the relation to quasi-Monte Carlo without implementing extra methods.
- The user explicitly approved the Step 4 local checkpoint commit on
  4 December 2026. Timing measurements and upload are outside that checkpoint.

## Step 5 assistance

- Extended the existing script for full-size warm-ups, three perf_counter
  repeats, shared pre-generated lists, separate phase costs, and medians.
  Kept both algorithms, generators and all tests unchanged.
- Kept draw-list cleanup outside generation timing, and output outside all
  timers. Defined total per repeat before taking the median; did not add
  phase medians and mislabel the result as a median total.
- Validated and retained every repeat in the one raw CSV. Preserved all
  previous accuracy values, added sqrt(m) * SE, and recorded the actual
  environment and file hashes in the progress notes.
- Reported the measured speed/stability tradeoff without claiming Welford
  is faster. Optional memory tracing was omitted to avoid extra code.
- The user approved the Step 5 local checkpoint commit on 4 December 2026.
  No upload is included or authorized.

## Step 6 assistance

- Reviewed code and raw results against the lab requirements. All 14 tests
  passed on the clean submission branch; no algorithm or test changes were
  needed and no measurements were regenerated.
- Corrected an earlier branch-base oversight: a PR would have included 97
  inherited Assignment1/audit paths. With explicit user approval, preserved
  the old branch and replayed the five approved Class6 commits onto freshly
  fetched course main. The code/results stayed identical; commit IDs changed.
- Added a short submission README with run commands, grid answers and links
  to the existing AI and progress records. No extra program files were added.
- The user authorized the replay and approved the final Step 6 documentation
  checkpoint on 4 December 2026. Publication requires separate approval.
