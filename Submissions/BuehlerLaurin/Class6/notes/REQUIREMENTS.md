# REQUIREMENTS (Class6)

Source: AlgorithmsFinance_Slides6-Lab.pdf (lab slide numbers as printed, "s.N"); lecture = AlgorithmsFinance_Slides6.pdf.
**Allowed packages (submission):** Python standard library only (lab s.2, s.8). Tests: unittest (stdlib); pytest only as a local runner for check/ (not a dependency).

| ID | Requirement | Source | Evidence | Status |
|---|---|---|---|---|
| R1 | normal_draws(m, seed): yields m draws, NormalDist().inv_cdf(u), u from random.Random(seed); u == 0 → draw again; generator kept separate from estimator | s.1, s.2 | tests/test_mc.py | open |
| R2 | price_call_mc(S0,K,r,sigma,T,draws): any iterable, returns (estimate, SE); ValueError if m<2 or S0,K,sigma,T ≤ 0 | s.2; lecture s.14 | tests | open |
| R3 | black_scholes_call → 9.9251 for running case | s.2; lecture s.9 | tests | open |
| R4 | tests first, red run recorded: 5-draw trace 10.0849/6.9217 (1e-4); 7×Z=0 → 1.9409, SE 0; K=1e9 → 0; one draw / σ=0 → error; same seed same result; normal_draws 1e5 mean/var/share<1.96 with justified tolerances; coverage m=1000 seeds 1–200 in 184..196 | s.3 | notes/red_run.txt, tests | open |
| R5 | v1 running sums s,s2 (negative-variance clamp explained); v2 Welford; both kept, same tests on both; note what changed; AI record | s.4 | tests, README | open |
| R6 | grid_draws(m) Z_i = Φ⁻¹((i−½)/m) to the unchanged pricer; m ∈ 10..1e5: abs error grid vs random (seed 42) + reported SE; rate from ratios; answer 3 grid questions | s.5 | results CSV, README | open |
| R7 | benchmark m ∈ 1e3..1e6, seed 42, same draws for both versions: time draws, estimation (pre-generated list), total separately; perf_counter, warm-up, 3 repeats, keep all, median; report estimate, SE, abs error, √m·SE (≈14.4); exclude printing/file writing | s.6, s.7 | bench.py, CSV | open |
| R8 | ONE raw CSV: version, m, seed, repeat, phase, seconds, estimate, standard_error | s.7 | results/results.csv | open |
| R9 | README: how to run tests, grid answers, AI record | s.9 | README.md | open |

## Optional (only if time)
- O1 tracemalloc peak at m=1e6, generator vs list (s.7).

## Grading goal
Minimal, functioning code that passes tests with independent expected values (s.8). Runtime: report Θ(m) scaling, no optimisation target.
