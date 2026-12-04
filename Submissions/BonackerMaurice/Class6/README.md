# Class 6 lab: PriceCallMC on synthetic draws

Tests: `python -m unittest test_mc -v` (the same tests run on both pricer versions).

## Sums → Welford
`price_call_mc_welford` replaces the running sums s, s2 with Welford's update (k, mean, M) and returns σ̂² = M/(m − 1); `price_call_mc_sums` is kept unchanged.
Why: s2 − m·Ĉ² subtracts two nearly equal numbers. With seven draws Z = 0 it rounds to about −4e-15, so the sums version needs a clamp at 0. Welford adds only d·(y − mean) ≥ 0, so M can't go negative and needs no clamp.
