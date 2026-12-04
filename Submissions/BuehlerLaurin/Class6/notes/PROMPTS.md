# PROMPTS (Class6)

Append every received prompt verbatim with id, time and author chat.

## P-001 (start, in-class lab) received 2026-12-04 16:23 from planning chat (Claude), skills v2.0.0-beta.6
Verbatim prompt kept in the Claude Code session; key content: Class 6 Lab, priorities correct > minimal code > runtime, stdlib only, R1-R9 as in notes/REQUIREMENTS.md, deadlines M1 +15 (tests red), M2 +35 (both versions green), M3 +55 (grid + benchmark + CSV), +65 README/push; Codex develop blind tests in parallel; commit only to class6-buehler.
Docs override (Laurin): README = only how to run tests, grid answers, AI record (slide 9); skip aif-docs full template; fact_check still applies.

## P-002 (fix) received 2026-12-04 16:35 from planning chat (Claude), based on 579d9dd
Confirmed A5 (exact BS reference), A6 (peak_bytes column), A1 (layout); stop at every M next time. F1 K = 109 with the seven Z = 0 draws -> estimate 0, SE 0 (both versions; keep K = 1e9 as extra; DECISIONS correction). F2 bench phase total = t_draws + t_est, drop streamed pass, rerun. F3 tests cleanup (import random at top, drop unused se), rerun python -m unittest -v. F4 fill notes/AI_LOG.md. F5 README: run tests + bench, sums -> Welford, grid answers from new results, 9.9251 rounded note; fact_check. Optional (<=10 min): skip exp when z <= z*. Codex: unittest tests, K = 109 with zero draws; collect after 'Codex fertig', commit check/ separately, run against solution commit. Stop after F1-F5 (+ Codex run), <= 8 lines + commit hash.
