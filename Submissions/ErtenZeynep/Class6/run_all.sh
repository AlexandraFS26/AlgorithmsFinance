#!/usr/bin/env bash
set -e

export PYTHONPATH=30_src
CONFIG_PATH="00_config/config.yaml"

test -f "$CONFIG_PATH"

echo "[10] Data and EDA - pending Stage 2"
echo "[20] Tests - pending Stage 3"
echo "[30] Pricing engine - pending Stage 4"
echo "[40] Benchmark - pending Stage 4"
echo "[50] Results - pending Stage 5"
echo "[60] Report - pending Stage 5"

