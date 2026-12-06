"""Build data/features.csv from the downloaded ABIDE files.
Usage: python scripts/build_features.py DATA_DIR OUT_CSV"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from brainage.features import build_table, feature_columns

df = build_table(sys.argv[1])
df.to_csv(sys.argv[2], index=False)
print(df.shape, "features:", len(feature_columns(df)))
print(df.groupby("site").agg(n=("age", "size"), controls=("control", "sum")).T.to_string())
