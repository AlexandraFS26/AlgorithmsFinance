# DECISIONS (Class6)

| ID | Decision / assumption | Who | When | Source / prompt |
|---|---|---|---|---|
| A1 | Layout: single module mc.py in the task root (no code/ package), tests/test_mc.py (unittest), bench.py, results/results.csv; REQUIREMENTS/INTERFACE live in notes/ so they are committed | Claude | 16:22 | P-001 (only code, tests, bench, CSV, README, notes/, check/ committed) |
| A2 | Errors are ValueError; m counts the draws actually consumed (empty iterable -> m = 0 -> error); r may be any float (task only restricts S0,K,sigma,T) | Claude | 16:22 | lab s.2 |
| A3 | Tolerances normal_draws (n = 1e5, seed 2026): 5 standard errors each: mean 0.016, variance 0.023, share<1.96 0.0025 | Claude | 16:22 | lab s.3 'justify each tolerance' |
| A4 | Local tool: pytest in scratch/.venv only for codex_handoff run on check/ (not a submission dependency) | Claude | 16:22 | aif-core |
