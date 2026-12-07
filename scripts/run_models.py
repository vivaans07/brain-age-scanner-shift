"""Stronger point models and conformalized quantile regression.
Usage: python scripts/run_models.py [models|cqr] [draws]
Set OMP_NUM_THREADS=1: gradient boosting stalls with many threads on some machines."""
import sys
from pathlib import Path

import pandas as pd

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root))
from brainage import deep_experiments as X  # noqa: E402

out = root / "results" / "models"
out.mkdir(parents=True, exist_ok=True)
df = pd.read_csv(root / "data" / "features.csv")
which = sys.argv[1] if len(sys.argv) > 1 else "models"
draws = int(sys.argv[2]) if len(sys.argv) > 2 else 100
if which == "models":
    X.run_models(df, n_draws=draws).to_csv(out / "raw_models.csv", index=False)
else:
    X.run_cqr(df, n_draws=draws).to_csv(out / "raw_cqr.csv.gz", index=False)
