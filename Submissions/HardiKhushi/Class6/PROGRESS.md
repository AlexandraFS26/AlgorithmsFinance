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
