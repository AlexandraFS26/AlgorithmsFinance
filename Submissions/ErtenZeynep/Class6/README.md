# Class 6 Lab: PriceCallMC

This submission prices a European call from synthetic normal draws using the required running-sums and Welford estimators. Runtime code uses only the Python standard library.

Verified delivery commit: `d2e2905` on branch `Erten_Zeynep_Assignment2`.

## Run

From this directory in PowerShell:

```powershell
$env:PYTHONPATH = "30_src"
python -m pytest -q
python 40_benchmark/benchmark.py
python 40_benchmark/memory.py
```

From Git Bash, the complete pipeline is:

```bash
bash run_all.sh
```

The final user-reported verification was `32 passed in 0.66s`.

## Grid answers

Against the task's rounded Black-Scholes reference `9.9251`, grid error fell from `0.428337` at `m = 10` to `0.00008182` at `m = 100000`. This is an overall observed rate of about `m^-0.93`. Seed-42 random error was irregular but fell from `3.40596` to `0.0263904`, an endpoint rate of about `m^-0.53`, consistent with Monte Carlo's expected `m^-1/2` behavior. The grid was faster in this one-dimensional problem.

The reported standard error has its sampling interpretation for independent random draws. It is not a valid uncertainty estimate for the deterministic grid: the grid has no seed, repeating it gives the same points, and a conventional repeated-seed coverage experiment is therefore undefined rather than nominally 95%.

A monthly path uses 12 dimensions. A full grid with 10 values per dimension needs `10^12` points, demonstrating the curse of dimensionality. This is why a simple grid can beat random sampling in one dimension but becomes impractical for paths; quasi-Monte Carlo instead uses low-discrepancy points without forming the full Cartesian grid.

Detailed trace, accuracy, runtime, memory, assumptions, and limitations are in `60_docs/report.md`. AI assistance is recorded in `60_docs/ai_log.md`; raw measurements are under `50_results/raw/`.

