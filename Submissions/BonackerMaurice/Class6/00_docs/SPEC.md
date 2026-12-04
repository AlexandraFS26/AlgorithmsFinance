# SPEC — Class 6 PriceCallMC (standard library only)
- `mc.py`: `normal_draws(m, seed)` (generator; `random.Random(seed)`, `NormalDist().inv_cdf(u)`, redraw if u == 0), `black_scholes_call(S0, K, r, sigma, T)`, `price_call_mc_sums` and `price_call_mc_welford(S0, K, r, sigma, T, draws)` → `(estimate, standard_error)`, one pass over any iterable; later `grid_draws(m)`.
- Input checks (only these): `ValueError` if m < 2 or any of S0, K, sigma, T ≤ 0. Running case S0 = K = 100, r = 0.04, σ = 0.2, T = 1.
- Payoff per draw: Y = e^(−rT)·max(S0·e^(0.02 + 0.2Z) − K, 0); estimate = mean Y, SE = sample sd(Y)/√m.

| Test (both pricers unless noted) | Expected | Found independently by |
|---|---|---|
| Black–Scholes running case | 9.9251 ± 1e-4 | d1 = 0.3, d2 = 0.1: 100·N(0.3) − 100e^(−0.04)·N(0.1) = 61.7911 − 51.8660 |
| Z = (0.5, −1, 1.5, 0, −0.5) | 10.0849, SE 6.9217, ± 1e-4 | hand: S_T − K = 12.7497, 0, 37.7128, 2.0201, 0; ×0.960789 → 12.2498, 0, 36.2340, 1.9409, 0; mean 10.0849; Σ(Y−Ȳ)² = 958.197, /4 → sd 15.4774, /√5 = 6.9217 |
| seven Z = 0 | 1.9409 ± 1e-4, SE 0 (abs ≤ 1e-6, never negative/NaN) | e^(−0.04)(100e^(0.02) − 100) = 0.960789 · 2.0201; all Y equal → variance 0 |
| K = 10⁹, the five Z above | estimate 0, SE 0 exactly | max S_T = 100e^0.32 = 137.7 < K, all payoffs 0 |
| one draw, zero draws; σ = 0; S0, K, T, σ ≤ 0 | `ValueError` | slide rule |
| same seed twice (normal_draws and pricer) | identical; other seed differs | determinism of `random.Random(seed)` |
| normal_draws(10⁵, 42): count, mean, variance, P(Z < 1.96) | 10⁵; 0 ± 0.0127; 1 ± 0.0179; 0.975 ± 0.0020 | 4 standard errors: 1/√m; √(2/m); √(0.975·0.025/m) |
| coverage, m = 1,000, seeds 1–200: \|Ĉ − 9.9251\| ≤ 1.96·SE | count in [184, 196] | Binomial(200, 0.95): mean 190, sd 3.08 → ±2 sd |

Run: `python -m unittest test_mc -v` in this folder.
