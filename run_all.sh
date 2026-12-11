#!/usr/bin/env bash
# Reproduce everything from scratch (about 10 minutes on a 4-core laptop CPU, no GPU).
set -euo pipefail
DATA_DIR="${1:-./raw/abide}"
python scripts/download_abide.py "$DATA_DIR"
mkdir -p data
python scripts/build_features.py "$DATA_DIR" data/features.csv
python scripts/run_experiments.py 20
python scripts/summarize.py
python scripts/run_deep.py all 200
python scripts/summarize_deep.py
python scripts/run_simulation.py
python scripts/run_disease_patterns.py
python scripts/new_site_demo.py
OMP_NUM_THREADS=1 python scripts/run_models.py models 100
OMP_NUM_THREADS=1 python scripts/run_models.py cqr 100
python scripts/summarize_models.py
python scripts/run_combat.py 200
python scripts/summarize_combat.py
