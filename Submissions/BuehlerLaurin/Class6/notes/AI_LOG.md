# AI log

Agents: Claude Code (main agent: requirements, tests, code, benchmark, README), Codex (independent blind tests from the task text only, in check/), planning chat (Claude: prompts P-001/P-002 and checkpoint review). Laurin decides and reviews every checkpoint.

| When | Agent | What | Accepted/corrected/rejected | Evidence |
|---|---|---|---|---|
| 16:22 | Claude Code | Tests first: slide trace, seven zero draws, errors, seeds, normal_draws statistics with 5-SE tolerances, coverage | accepted | notes/red_run.txt, tests/test_mc.py |
| 16:22 | Claude Code | Hand trace of the five draws (10.084945, SE 6.921701) checked against lecture s.16 | accepted | notes/TRACE.md |
| 16:23 | Claude Code | Version 1 running sums with clamp max(var, 0): seven Z = 0 draws give s2 − mĈ² = −3.55e−15 | accepted (clamp needed, see TRACE) | notes/TRACE.md, tests |
| 16:23 | Claude Code | Version 2 Welford update as on lab s.4; both kept, same test class on both | accepted | mc.py, notes/green_run.txt |
| 16:25 | Claude Code | Error reference = exact Black–Scholes 9.925054 instead of rounded 9.9251 | accepted by Laurin (A5) | notes/DECISIONS.md |
| 16:25 | Claude Code | Read lab s.3 "K = 109" as K = 10^9 | corrected by Laurin (C1): K = 109 with the seven zero draws; 10^9 test kept as extra | notes/DECISIONS.md, tests |
| 16:25 | Claude Code | Benchmark "total" as a third, streamed timing pass | corrected by Laurin (C2): total = draws + estimate | bench.py, notes/bench_summary.txt |
| 16:25 | Claude Code | Extra CSV column peak_bytes for the optional tracemalloc rows | accepted by Laurin (A6) | results/results.csv |
| 16:35 | Planning chat | Test cleanup (import at top, unused variable) | accepted | tests/test_mc.py |
| – | Claude Code | Rejected own ideas: no CLI options, no plotting, no separate summary CSV (slide 8: no bells and whistles; one raw CSV) | rejected | – |
| 16:23 | Codex | Blind tests from notes/TASK.md, REQUIREMENTS, INTERFACE (no solution code seen), job 20261204T162310_develop | pending: collected tests are committed separately, then run against the solution commit | check/ |
| 16:38 | Planning chat / Claude Code | Optional z* shortcut to skip exp for out-of-the-money draws | rejected after measurement (small gain, extra boundary argument; see DECISIONS D-opt) | notes/DECISIONS.md |
