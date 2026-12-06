#!/usr/bin/env bash
# Reproduce everything from scratch (about 5 minutes on a 4-core laptop CPU, no GPU).
set -euo pipefail
DATA_DIR="${1:-./raw/abide}"
python scripts/download_abide.py "$DATA_DIR"
mkdir -p data
python scripts/build_features.py "$DATA_DIR" data/features.csv
python scripts/run_experiments.py 20
python scripts/summarize.py
