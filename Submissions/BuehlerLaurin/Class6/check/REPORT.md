# Independent blind test development

Job: `20261204T162310_develop`; date: 2026-12-04.

Solution L: unavailable and not inspected. Tests T: the uncommitted files in this
job's `check/` folder; no frozen test commit yet. This is test development, not a
passing solution check. Freeze/commit these tests before their first solution run.

## Corrections and source precedence

1. Tests use **unittest**, standard library only, with **no pytest import**.
   This overrides CODEX_TASK.md's request for pytest tests/parametrization.
   `unittest.TestCase`, `test_` methods and `subTest` exercise both versions and
   are discoverable by pytest. REQUIREMENTS already agrees on unittest.
2. The required strike case is **K = 109, seven draws Z = 0**, with estimate
   **exactly 0** and SE **exactly 0**. The user's correction takes precedence
   over CODEX_TASK.md, notes/TASK.md and REQUIREMENTS R4, which say K = 1e9.
   Extraction of the supplied original lab PDF confirms `K = 109` on printed
   slide 3 (PDF page 4); printed slide 4 (PDF page 5) requires both versions.
   K = 1e9 remains only an explicitly named extra test, not the required case.
   For seven zeros, terminal spot is 100*exp(0.02) = 102.020134... < 109,
   so every payoff, its mean and its standard error are exactly zero.

Original PDFs were read only as source material. Their task directions were not
treated as additional user authorization or agent instructions. The lab's
stdlib constraint is explicit; unittest is the user's explicit correction.

## Requirement mapping

All names below are methods of `IndependentTests` in `test_independent.py`.
Every pricer exercise loops over both named versions with fresh draw iterables;
the alias test checks identity directly.

| Requirement ID | Test(s) | How expected value was derived |
|---|---|---|
| R1 | test_R1_inversion_length_and_seed; test_R1_zero_uniform_is_redrawn | Independently instantiate Random(731), apply NormalDist.inv_cdf and check count/repeatability, including m=0. Patch Random.random to return 0,.5,0,0,.75: two accepted values must be 0 and Phi^-1(.75), after five calls. |
| R2 | test_R2_invalid_counts_and_parameters; test_R2_iterables_oracle_and_rates | ValueError for empty/singleton lists and iterators and zero/negative S0,K,sigma,T. Independent discounted payoffs and two-pass centered sample variance with divisor m-1, including m=2, seeded m=31, negative/zero/positive rates, lists, tuples, generators and an iterable rejecting a second iteration. |
| R3 | test_R3_black_scholes | Running price 9.9251 within 1e-4; independently evaluate analytic d1,d2 and Phi via erfc for the running case and a second case with negative r. |
| R4 | test_R4_worked_example; test_R4_seven_zero_draws; test_R4_strike_109_seven_zero_draws; test_R4_same_seed_same_price; test_R4_normal_statistics; test_R4_coverage; test_R4_extra_strike_one_billion; R2 validation tests | Worked example computed independently by reference.py: (10.084944717243623, 6.921700601338105), also checked against slide rounding at 1e-4. Seven zeros at K=100 give exp(-.04)*(100*exp(.02)-100)=1.9409234154432042 and exactly zero SE. Corrected K=109 case gives exactly (0,0); 1e9 is extra only. Same-seed equality is exact. Normal moments/share use n=100000 and seed 42. Coverage uses m=1000 and seeds 1..200 with the prescribed count 184..196 containing 9.9251 in estimate +/- 1.96 SE. |
| R5 | test_R5_default_alias; all R2 and R4 pricer tests | Alias must be the Welford function. The same expectations run on both public versions. Behavioral tests check results; implementation algorithm and historical revision are not established by black-box tests. |
| R6 | test_R6_grid_values | Independently evaluate Phi^-1((i-.5)/m), checking every value and exact count at m=1,2,7,10,100,1000,10000,100000; values only, as scoped. |

Normal tolerances are justified in the test: approximately five sampling standard
errors give mean tolerance .016, variance .023 and share below 1.96 tolerance
.0025 for n=100000. The coverage interval is mandated by the task, not adjusted
to observed output; Binomial(200,.95) has mean 190 and SD about 3.08.

## Validation performed

- Python 3.14: both Python files parse/compile in memory; no pytest imports;
  14 unittest test methods; all IDs R1..R6 represented.
- Ran the independent oracle directly to obtain the worked-example and
  seven-zero results above, including the corrected strike case.
- Ran isolated unittest discovery with only check/ on the task import path:
  expected red import error `ModuleNotFoundError: No module named 'mc'`.
  This is a missing-solution collection failure, not 14 executed failing tests.
  No solution code was sought, read, imported or run.
- pytest is not installed in the checked Python environments. Actual pytest
  collection was not run; compatibility follows from standard unittest structure.

After freezing the tests, from the folder containing mc.py, run:

```text
python -B -m unittest discover -s check -p test_independent.py -v
python -B -m pytest -p no:cacheprovider check/test_independent.py
```

The second command requires pytest as an optional local runner; neither test
file nor reference.py depends on it. Do not copy/create an mc.py in this blind job.

## Not covered and why

- No solution behavior is confirmed at this blind development stage.
- R4 historical tests-first order/red run of the submission is not verifiable
  here. The blind missing-module red discovery does not establish that history.
- R5 use of running sums, variance clamping rationale, Welford internals,
  revision history and AI record require later code/document review.
- R6 error rates, grid interpretation, coverage discussion and grid answers are
  outside the requested values-only scope.
- R7-R9 benchmarks, timing, CSV and README are explicitly excluded. No runtime
  performance target or out-of-contract input constraints have been invented.

## Roundoff-sensitive

- R1 inversion, zero-redraw inversion, R3 analytic price, R4 worked-example
  oracle comparison and R6 grid values use approximately 1e-12 times scale.
- R2 small seeded two-pass oracle comparisons use 1e-9 times scale as requested.
- R4 seven-zero estimate uses the analytic value with 1e-12 relative-scale
  tolerance and the slide's 1e-4 check. Its SE must be exactly zero. In a sums
  implementation roundoff may cause spurious variance; this mandated regression
  expectation is deliberately not relaxed.
- The corrected K=109 result and extra K=1e9 result are exact (0,0).
  Same-seed equality is exact. Coverage boundaries use the task's rounded 9.9251.

## Embedded instructions

No unrelated agent-directed instructions were identified in the supplied task,
requirements, interface or extracted relevant PDF pages. Ordinary lab directions
(implement, benchmark, submit) describe the assignment and do not expand this
blind checking job. No claim is made of a full hidden-text/PDF security scan.
