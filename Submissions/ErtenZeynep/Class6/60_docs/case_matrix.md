# Synthetic Case Matrix

No external dataset exists, so EDA is not applicable. All cases are constructed in memory and generated on demand. Generated draws must not be persisted.

The normal-check tolerances are fixed before implementation. At `n = 100000`, the standard errors are about `0.00316` for the mean, `0.00447` for the variance, and `0.00049` for the share below `1.96`. The configured tolerances of `0.01`, `0.02`, and `0.0025` are therefore conservative without making the checks vacuous.

| ID | Class | Source and exact construction | Valid? | Independent expected result | Mutation expectation | Task rule |
|---|---|---|---|---|---|---|
| C01 | Normal | Running parameters with fixed draws `(0.5, -1.0, 1.5, 0.0, -0.5)` | Yes | Estimate `10.0849`; standard error `6.9217`; tolerance `1e-4` | Tuple unchanged | PDF page 3 trace |
| C02 | Boundary | Running parameters with seven draws equal to `0.0` | Yes | Estimate `1.9409`; standard error exactly `0.0` | Input list unchanged | PDF pages 3-4 |
| C03 | Boundary | Running parameters except `K = 10**9`, using the C01 draws | Yes | Estimate and standard error both `0.0` | Input tuple unchanged | PDF page 3 |
| C04 | Invalid | Running parameters with one draw `(0.0,)` | No | Raise an error because `m < 2` | Input tuple unchanged | PDF pages 2-3 |
| C05 | Invalid | Running parameters with an empty iterable | No | Raise an error because `m < 2` | Iterable is consumed once | PDF page 2 |
| C06 | Invalid | Set `S0 = 0`; otherwise use the running case and C01 draws | No | Raise an error | Draws remain unchanged | PDF page 2 |
| C07 | Invalid | Set `K = 0`; otherwise use the running case and C01 draws | No | Raise an error | Draws remain unchanged | PDF page 2 |
| C08 | Invalid | Set `sigma = 0`; otherwise use the running case and C01 draws | No | Raise an error | Draws remain unchanged | PDF pages 2-3 |
| C09 | Invalid | Set `T = 0`; otherwise use the running case and C01 draws | No | Raise an error | Draws remain unchanged | PDF page 2 |
| C10 | Adversarial | Pass C01 values through a one-shot generator rather than a sequence | Yes | Same output as C01; proves any iterable is accepted | Generator consumed once | PDF page 2 |
| C11 | Reproducibility | Call `normal_draws(1000, 42)` twice | Yes | Both complete ordered outputs are equal | No caller input to mutate | PDF pages 2-3 |
| C12 | RNG boundary | Patch the module's RNG stream to return `0.0, 0.5, 0.75` and request two draws | Yes | Zero is rejected; outputs are approximately `(0.0, 0.67448975)` | Controlled stream advances three times | PDF page 2 |
| C13 | Distribution | Generate `100000` draws with seed `42` | Yes | `abs(mean) <= 0.01`, `abs(sample_variance - 1) <= 0.02`, and share below `1.96` differs from `0.975` by at most `0.0025` | No caller input to mutate | PDF page 3; tolerances justified above |
| C14 | Coverage | For seeds `1..200`, price `m = 1000` draws and form `estimate +/- 1.96 * standard_error` | Yes | Between `184` and `196` intervals contain `9.9251` | Each generated stream used once | PDF page 3 |
| C15 | Grid symmetry | `grid_draws(2)` uses probabilities `0.25` and `0.75` | Yes | Values are approximately `(-0.67448975, 0.67448975)` in that order | No caller input to mutate | PDF page 5 formula |
| C16 | Grid comparison | Grid and seed-42 random draws for configured grid sizes | Yes | Record absolute error and reported standard error; do not prescribe measured values | Pricer does not alter materialized draws | PDF page 5 |
| C17 | Analytic check | Black-Scholes function with running parameters | Yes | Price is `9.9251` within `1e-4` | Scalar inputs unchanged | PDF page 2 |
| C18 | Version agreement | Apply both pricer versions to the C01 fixed draws | Yes | Estimate and standard-error differences are each at most `1e-12` | Shared input tuple unchanged | PDF pages 4 and 6 |

## Generator specification

- `normal_draws(m, seed)` creates its own `random.Random(seed)` instance and lazily maps nonzero uniforms through `statistics.NormalDist().inv_cdf`.
- `grid_draws(m)` lazily maps `(i - 0.5) / m`, for `i = 1..m`, through the same inverse CDF.
- Generation occurs outside timed estimation regions; benchmark generation and estimation are reported as separate phases.
- The benchmark materializes one draw list per size for fair comparison of the two pricer versions.
- Streamed draws are used separately only for the optional memory comparison at the configured size.
- No anomaly repair, cleaning, leakage analysis, or real-data acceptance step applies because there is no provided dataset.

