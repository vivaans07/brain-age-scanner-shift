"""Walk a held-out ABIDE site through calibrate_new_site with different amounts
of local data, and report coverage on its remaining healthy scans.
Usage: python scripts/new_site_demo.py [SITE ...]"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root))
from brainage.features import feature_columns  # noqa: E402
from brainage.recipe import calibrate_new_site  # noqa: E402

df = pd.read_csv(root / "data" / "features.csv")
F = feature_columns(df)
sites = sys.argv[1:] or ["MAX_MUN", "YALE", "NYU"]
lines = ["# New-site walkthrough\n"]
for site in sites:
    ctl = df[df.control]
    src, tgt = ctl[ctl.site != site], ctl[ctl.site == site].sample(frac=1, random_state=0)
    pat = df[(df.site == site) & ~df.control]
    lines.append(f"## {site} ({len(tgt)} healthy, {len(pat)} patient scans)\n")
    runs = [(0, False, True), (0, True, True), (3, False, True), (8, False, True),
            (22, False, True), (22, False, False)]
    for k, use_pat, free in runs:
        if len(tgt) - k < 5:
            continue
        healthy, test = (tgt.iloc[:k], tgt.iloc[k:]) if k else (None, tgt)
        if True:
            cal = calibrate_new_site(src, F, healthy=healthy, patients=pat if use_pat else None,
                                     expected_share_sick=0.3 if use_pat else None,
                                     expected_years_seen=1.0 if use_pat else None,
                                     assumption_free=free)
            lo, hi = cal.interval(test[F].values)
            a = test.age.values
            cov, w = np.mean((lo <= a) & (a <= hi)), np.median(hi - lo)
            what = "patient scans only" if use_pat else (f"{k} healthy scans" if k else "no local data")
            if k >= 22:
                what += ", assumption-free" if free else ", shift method"
            lines.append(f"**{what}:** coverage {100 * cov:.0f}% on {len(a)} held-out healthy scans, "
                         f"median width {w:.1f} years.\n")
            lines += [f"- {m}" for m in cal.log]
            lines.append("")
out = root / "results" / "new_site_demo.md"
out.write_text("\n".join(lines))
print("\n".join(lines))
