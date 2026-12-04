# AI log

Agents: Claude Code (main agent: requirements, tests, code, benchmark, README), Codex (independent blind tests from the task text only, in check/), planning chat (Claude: prompts P-001/P-002 and checkpoint review). Laurin decides and reviews every checkpoint.

| When | Agent | What | Accepted/corrected/rejected | Evidence |
|---|---|---|---|---|
| 16:22 | Claude Code | Tests first: slide trace, seven zero draws, errors, seeds, normal_draws statistics with 5-SE tolerances, coverage | accepted | notes/red_run.txt, tests/test_mc.py |
| 16:22 | Claude Code | Hand trace of the five draws (10.084945, SE 6.921701) checked against lecture s.16 | accepted | notes/TRACE.md |
| 16:23 | Claude Code | Version 1 running sums with clamp max(var, 0): seven Z = 0 draws give s2 − mĈ² = −3.55e−15 | accepted (clamp needed, see TRACE) | notes/TRACE.md, tests |
| 16:23 | Claude Code | Version 2 Welford update as on lab s.4; both kept, same test class on both | accepted | mc.py, notes/green_run.txt |
| 16:25 | Claude Code | Error reference = exact Black–Scholes 9.925054 instead of rounded 9.9251 | accepted by Laurin (A5) | notes/DECISIONS.md |
| 16:25 | Claude Code | Read lab s.3 "K = 109" as K = 10^9 | corrected: found by the planning chat's review, confirmed by Laurin (C1): K = 109 with the seven zero draws; 10^9 test kept as extra | notes/DECISIONS.md, tests |
| 16:25 | Claude Code | Benchmark "total" as a third, streamed timing pass | corrected: deviation from slide 6 found by an independent review agent, confirmed by Laurin (C2): total = draws + estimate | bench.py, notes/bench_summary.txt |
| 16:25 | Claude Code | Extra CSV column peak_bytes for the optional tracemalloc rows | accepted by Laurin (A6) | results/results.csv |
| 16:35 | Planning chat | Test cleanup (import at top, unused variable) | accepted | tests/test_mc.py |
| – | Claude Code | Rejected own ideas: no CLI options, no plotting, no separate summary CSV (slide 8: no bells and whistles; one raw CSV) | rejected | – |
| 16:23 | Codex | Blind tests from notes/TASK.md, REQUIREMENTS, INTERFACE (no solution code seen), job 20261204T162310_develop | collected 16:44, committed alone as T1 (7d1b4db); run against 7d1b4db: pass, 14 passed, 86 subtests (pytest), unittest 14 OK | check/LAST_CHECK.json, notes/check_unittest.txt |
| 16:38 | Planning chat / Claude Code | Optional z* shortcut to skip exp for out-of-the-money draws | rejected after measurement (small gain, extra boundary argument; see DECISIONS D-opt) | notes/DECISIONS.md |
| 16:46 | Planning chat / Claude Code | Bind rng.random and inv_cdf to locals in normal_draws | rejected after measurement: draws median at m = 1e6 sums 0.311 s (before 0.316), welford 0.418 s (before 0.343), noisy run; rule 'keep only if lower' not met, reverted; CSV of the unchanged code kept | notes/DECISIONS.md |
| 16:45 | Claude Code | codex_handoff run failed to create the worktree (Windows long paths in other students' folders); rerun with core.longpaths=true for that command only (env, no repo config change) | accepted | check/LAST_CHECK.json |
| 16:59 | Planning chat / Claude Code | Shorter loops via enumerate / generator expression (claimed equal speed on Python 3.13) | rejected after measurement on this machine: sums 1.059x, welford 1.076x slower (grid 0.960x), results identical; reverted (DECISIONS D-p4) | notes/DECISIONS.md |
