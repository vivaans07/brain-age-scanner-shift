"""ComBat harmonization vs the output shift, leaving each ABIDE site out.
Usage: python scripts/run_combat.py [draws]  -> results/combat/raw_combat.csv.gz"""
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from brainage.deep_experiments import run_combat  # noqa: E402

root = Path(__file__).resolve().parents[1]
draws = int(sys.argv[1]) if len(sys.argv) > 1 else 100
df = pd.read_csv(root / "data" / "features.csv")
out = root / "results" / "combat"
out.mkdir(parents=True, exist_ok=True)
run_combat(df, n_draws=draws).to_csv(out / "raw_combat.csv.gz", index=False)
