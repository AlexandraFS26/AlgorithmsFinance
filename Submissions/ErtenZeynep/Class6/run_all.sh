#!/usr/bin/env bash
set -e

export PYTHONPATH=30_src
CONFIG_PATH="00_config/config.yaml"

test -f "$CONFIG_PATH"

echo "[10] Data and EDA - no external data; synthetic configuration only"
echo "[20] Tests"
python -m pytest -q
echo "[30] Pricing engine"
python -c "import pricing"
echo "[40] Benchmark"
python 40_benchmark/benchmark.py
python 40_benchmark/memory.py
echo "[50] Results"
test -f 50_results/raw/benchmark.csv
test -f 50_results/raw/memory.csv
echo "[60] Report"
test -f README.md
test -f 60_docs/report.md
test -f 50_results/environment.txt

