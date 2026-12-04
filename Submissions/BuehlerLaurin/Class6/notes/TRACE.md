# TRACE: five draws by hand (lab s.3/s.4, lecture s.16)

a = (r − σ²/2)T = 0.04 − 0.02 = 0.02, v = σ√T = 0.2, discount e^−0.04 = 0.960789.

| i | Z | S_T = 100·e^(0.02+0.2Z) | payoff | Y = 0.960789·payoff |
|---|---|---|---|---|
| 1 | 0.5 | 100·e^0.12 = 112.7497 | 12.7497 | 12.249763 |
| 2 | −1.0 | 100·e^−0.18 = 83.5270 | 0 | 0 |
| 3 | 1.5 | 100·e^0.32 = 137.7128 | 37.7128 | 36.234037 |
| 4 | 0.0 | 100·e^0.02 = 102.0201 | 2.0201 | 1.940923 |
| 5 | −0.5 | 100·e^−0.08 = 92.3116 | 0 | 0 |

Ĉ5 = (12.249763 + 36.234037 + 1.940923)/5 = 50.424723/5 = 10.084945.
σ̂²_Y = Σ(Y−Ĉ)²/4; SE = σ̂_Y/√5 = 6.921701 (lecture s.16: 15.48/2.236 = 6.92). Checked with a calculator script (not the solution code): C = 10.084944717, SE = 6.921700601.

Seven draws Z = 0: every Y = 0.960789·2.020134 = 1.9409234; true variance 0.
Running sums in float: s2 − 7·Ĉ² = −3.55e−15 (computed), so (s2 − mĈ²)/(m−1) < 0 and sqrt fails: version 1 clamps at 0. Welford: δ = 0 after the first draw, M stays exactly 0.
