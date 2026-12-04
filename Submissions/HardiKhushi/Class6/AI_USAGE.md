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
