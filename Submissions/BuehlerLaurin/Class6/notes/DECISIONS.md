# DECISIONS (Class6)

| ID | Decision / assumption | Who | When | Source / prompt |
|---|---|---|---|---|
| A1 | Layout: single module mc.py in the task root (no code/ package), tests/test_mc.py (unittest), bench.py, results/results.csv; REQUIREMENTS/INTERFACE live in notes/ so they are committed | Claude | 16:22 | P-001 (only code, tests, bench, CSV, README, notes/, check/ committed) |
| A2 | Errors are ValueError; m counts the draws actually consumed (empty iterable -> m = 0 -> error); r may be any float (task only restricts S0,K,sigma,T) | Claude | 16:22 | lab s.2 |
| A3 | Tolerances normal_draws (n = 1e5, seed 2026): 5 standard errors each: mean 0.016, variance 0.023, share<1.96 0.0025 | Claude | 16:22 | lab s.3 'justify each tolerance' |
| A4 | Local tool: pytest in scratch/.venv only for codex_handoff run on check/ (not a submission dependency) | Claude | 16:22 | aif-core |
| A5 | Error reference in bench = exact black_scholes_call (9.925054), not the rounded 9.9251: grid error at m=1e5 (3.6e-5) is below the 5e-5 rounding | Claude | 16:25 | lab s.5/s.7 |
| A6 | One CSV with the 8 required columns plus peak_bytes (empty except the two optional tracemalloc rows, phase peak_stream/peak_list) | Claude | 16:25 | lab s.7 (optional memory) |
| A7 | grid version = Welford pricer on grid_draws; all three versions run m = 10..1e6 (covers s.5 range 10..1e5 and s.6 range 1e3..1e6); phase total = pricer on streamed generator (draws + estimation in one pass) | Claude | 16:25 | lab s.5, s.6 |
| C1 | Correction (P-002, F1): lab s.3 'K = 109' means K = 109 with the seven Z = 0 draws (S_T = 102.02 < 109 -> estimate 0, SE 0); I had read it as K = 10^9. Test added for both versions; K = 1e9 test kept as extra | Laurin | 16:35 | lab s.3 |
| C2 | Correction (P-002, F2): bench phase total = t_draws + t_est of the same repeat (slide 6 'and their total'); streamed third pass dropped; bench rerun | Laurin | 16:35 | lab s.6 |
| D-opt | Optional z* shortcut (skip exp when z <= (ln(K/S0) - a)/v) measured in scratch, not kept: estimates identical on seed-42 and grid draws m = 1e3..1e6, but estimate phase only 5-7 % faster at m = 1e6 (25-30 % at 1e5, noisy) and the equality at the z* boundary is not guaranteed under float rounding; minimal code ranks above runtime (P-001) | Claude | 16:38 | P-002 optional |
| D-loc | P-003 normal_draws local binding: draws median at m = 1e6 sums 0.311 s (before 0.316), welford 0.418 s (before 0.343); grid draws also slower in the same run (noise); keep-rule not met -> reverted, committed CSV (unchanged code) kept | Laurin rule, Claude | 16:46 | P-003 |
| D-p4 | P-004 shorter loops (grid_draws generator expression, enumerate in both pricers) measured vs dac6f72, m = 1e6, seed 42, 7 alternating rounds, median: sums 0.4255 -> 0.4505 s (1.059), welford 0.5225 -> 0.5622 s (1.076), grid_draws 0.3809 -> 0.3657 s (0.960); results identical; keep rule (all <= 1.03) not met -> reverted to dac6f72 | Laurin rule, Claude | 16:59 | P-004 |
