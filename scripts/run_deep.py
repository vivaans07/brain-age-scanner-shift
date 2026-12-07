"""Run the second-stage experiments. Usage: python scripts/run_deep.py [scan|patients|age|all] [draws]"""
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from brainage import deep_experiments as X  # noqa: E402

root = Path(__file__).resolve().parents[1]
df = pd.read_csv(root / "data" / "features.csv")
out = root / "results" / "deep"
out.mkdir(parents=True, exist_ok=True)
which = sys.argv[1] if len(sys.argv) > 1 else "all"
draws = int(sys.argv[2]) if len(sys.argv) > 2 else 200

if which in ("scan", "all"):
    X.run_scan_count(df, n_draws=draws).to_csv(out / "raw_scan_count.csv.gz", index=False)
if which in ("patients", "all") and hasattr(X, "run_patient_calibration"):
    X.run_patient_calibration(df, n_draws=draws).to_csv(out / "raw_patient_calibration.csv.gz", index=False)
if which in ("age", "all") and hasattr(X, "run_age_fair"):
    X.run_age_fair(df, n_draws=draws).to_csv(out / "raw_age_fair.csv.gz", index=False)
