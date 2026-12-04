# Class 6: Monte Carlo call pricing

Python standard library only. Run from this folder:

```sh
python3 -B -m unittest -v
python3 -B benchmark.py > results/results.csv
```

The second command regenerates the CSV; median timings appear in the terminal.
`price_call_mc_sums` is the original estimator; `price_call_mc` uses Welford.
The saved CSV has 82 rows, including all three timing repeats. Per-repeat
total time is generation plus estimation; both versions share the same draws.

Grid answers: observed endpoint error rates are about m^-0.93 for the grid
and m^-0.53 for random seed 42 over m=10 to 100000. Random wins at m=100;
its realized error fluctuates. Errors use the rounded reference 9.9251.
The deterministic grid's reported SE does not justify a confidence interval;
seeds have no effect, and at m=1000 all 200 identical intervals contain 9.9251.
A 12-dimensional grid with 10 values per dimension needs 10^12 points.
Quasi-Monte Carlo distributes points without enumerating the full grid.

AI assisted with planning, implementation, tests and interpretation; accepted
suggestions and corrections are recorded in [AI_USAGE.md](AI_USAGE.md).
Measurements, tolerances, provenance and commit history are in
[PROGRESS.md](PROGRESS.md). Optional memory tracing was not performed.
