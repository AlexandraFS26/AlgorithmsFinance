# Ranked Optimization Decisions

1. **Use Welford updates for variance.** Expected complexity remains `O(m)` time and `O(1)` auxiliary memory. The benefit is numerical stability rather than asymptotic speed. Correctness risk is low because both versions retain the same payoff formula and unchanged tests. Effort is low. Status: implemented because the task requires the revision.
2. **Stream draws when cross-version reuse is unnecessary.** Expected memory changes from `O(m)` for a list to `O(1)` for a generator; runtime complexity remains `O(m)`. The risk is accidental reuse of a one-shot iterator. Effort is low. Measured peak traced memory at `m = 1000000` was `3328` bytes streamed versus `32450976` bytes stored, with identical price outputs.

No additional runtime optimization is proposed. The required local benchmark already shows approximately constant seconds per path, and changing the inverse-CDF method or adding dependencies would violate the task's standard-library and minimal-code constraints. No profiling-driven code change was made.
