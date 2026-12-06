"""Run the leave-one-site-out experiment and save raw per-scan results.
Usage: python scripts/run_experiments.py [REPS]"""
import pathlib
import sys
import time

import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from brainage.experiment import run_all  # noqa: E402

reps = int(sys.argv[1]) if len(sys.argv) > 1 else 20
df = pd.read_csv(ROOT / "data" / "features.csv")
t = time.time()
cov, patients = run_all(df, reps=reps)
out = ROOT / "results"
out.mkdir(exist_ok=True)
cov.to_csv(out / "raw_coverage.csv.gz", index=False)
patients.to_csv(out / "raw_patient_test.csv.gz", index=False)
print(f"done in {time.time() - t:.0f}s: {len(cov)} interval rows, {len(patients)} patient-test rows")
