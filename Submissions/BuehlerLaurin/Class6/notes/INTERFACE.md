# INTERFACE (Class6)

Module `mc.py` in the task folder root (`import mc` with the task folder on sys.path). Standard library only.

| Function | Input | Output |
|---|---|---|
| `normal_draws(m, seed)` | int m ≥ 0, seed for `random.Random` | generator of m floats, `NormalDist().inv_cdf(u)`, u from `random.Random(seed).random()`, u == 0 redrawn |
| `grid_draws(m)` | int m ≥ 1 | generator of `NormalDist().inv_cdf((i - 0.5) / m)`, i = 1..m |
| `black_scholes_call(S0, K, r, sigma, T)` | floats | Black–Scholes call price |
| `price_call_mc_sums(S0, K, r, sigma, T, draws)` | draws: any iterable of floats (Z), consumed once | `(estimate, standard_error)`; version 1, running sums s, s2 |
| `price_call_mc_welford(S0, K, r, sigma, T, draws)` | same | same; version 2, Welford update |
| `price_call_mc` | alias of `price_call_mc_welford` | |

Y_i = e^(−rT) · max(S0 · e^((r − σ²/2)T + σ√T·Z_i) − K, 0); estimate = mean of Y; SE = sqrt(σ̂²_Y / m) with σ̂²_Y the sample variance (divisor m − 1).
Errors: `ValueError` if m < 2 (number of draws, incl. empty iterable) or any of S0, K, sigma, T ≤ 0. r may be any float.
Running case S0 = K = 100, r = 0.04, sigma = 0.2, T = 1: black_scholes_call = 9.9251 (4 d.p.).
