"""Tables for the model comparison and CQR -> results/models/summary.md"""
from pathlib import Path

import numpy as np
import pandas as pd

root = Path(__file__).resolve().parents[1]
out = root / "results" / "models"
m = pd.read_csv(out / "raw_models.csv")
L = ["# Stronger models and quantile regression\n"]
t = m.groupby("model", sort=False).agg(
    **{"error, familiar sites (yrs)": ("mae_familiar", "mean"),
       "error, new site (yrs)": ("mae_new_site", "mean"),
       "site offset (% of age)": ("site_offset", lambda x: 100 * (np.exp(x) - 1).mean()),
       "pull toward mean age": ("pull_to_mean", "mean"),
       "coverage, no fix (%)": ("coverage_no_fix", lambda x: 100 * x.mean()),
       "worst site, no fix (%)": ("coverage_no_fix", lambda x: 100 * x.min()),
       "coverage, 10-scan shift + 90/90 (%)": ("coverage_shift_90_90", lambda x: 100 * x.mean()),
       "worst site, shift (%)": ("coverage_shift_90_90", lambda x: 100 * x.min()),
       "width, shift (yrs)": ("width_shift_90_90", "median")})
L.append(f"{m.site.nunique()} held-out sites. 'Pull toward mean age' is the within-site slope of "
         "error on log age (0 = none, 1 = predicts the same age for everyone).\n")
L.append(t.round(2).to_markdown() + "\n")
off = m.pivot(index="site", columns="model", values="site_offset")
L.append("Do models agree on which sites are shifted? Correlation of site offsets with ridge's: "
         + ", ".join(f"{c} {off['ridge'].corr(off[c]):.2f}" for c in off.columns if c != "ridge") + "\n")

c = pd.read_csv(out / "raw_cqr.csv.gz")
B = ["<12", "12-18", "18-30", "30+"]
rows = []
for meth, g in c.groupby("method", sort=False):
    d = {"method": meth, "overall (%)": 100 * g.coverage.mean(),
         "median width (yrs)": g.width.replace(np.inf, np.nan).median()}
    for b in B:
        d[b] = 100 * (g[f"cov_{b}"].fillna(0) * g[f"n_{b}"]).sum() / g[f"n_{b}"].sum()
    rows.append(d)
L.append("## Age bands: CQR vs age-corrected inversion (both with the 10-scan shift)\n")
L.append(pd.DataFrame(rows).set_index("method").round(1).to_markdown() + "\n")
(out / "summary.md").write_text("\n".join(L))
print("\n".join(L))

# figure: two panels, one axis each
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False})
fig, ax = plt.subplots(1, 2, figsize=(11, 4.4))
mae = t[["error, familiar sites (yrs)", "error, new site (yrs)"]]
x = np.arange(len(mae))
w = 0.38
for i, (col, colr) in enumerate(zip(mae.columns, ["#257de0", "#f47230"])):
    ax[0].bar(x + (i - 0.5) * w, mae[col], w - 0.02, color=colr, label=col.split(",")[1].split("(")[0].strip())
ax[0].set_xticks(x, [s.replace(" + ", "\n+ ") for s in mae.index], fontsize=8)
ax[0].set_ylabel("mean absolute error (years)")
ax[0].set_title("Stronger models fit familiar sites, not new ones", fontsize=10, loc="left")
ax[0].legend(frameon=False, fontsize=8)
ax[0].grid(axis="y", color="#e5e5e5", lw=0.6); ax[0].set_axisbelow(True)

bt = pd.DataFrame(rows).set_index("method")[B]
x = np.arange(len(B))
for i, (meth, colr) in enumerate(zip(bt.index, ["#257de0", "#f47230"])):
    ax[1].bar(x + (i - 0.5) * w, bt.loc[meth], w - 0.02, color=colr, label=meth)
ax[1].axhline(90, color="#777", lw=1, ls="--"); ax[1].text(3.55, 90.5, "target 90%", fontsize=8, color="#555", ha="right")
ax[1].set_xticks(x, ["under 12", "12-18", "18-30", "30+"])
ax[1].set_ylim(0, 108); ax[1].set_ylabel("coverage of 90% intervals (%)")
ax[1].set_title("Quantile regression over-covers the young, still misses 30+", fontsize=10, loc="left")
ax[1].legend(frameon=False, fontsize=8, loc="upper center", bbox_to_anchor=(0.5, -0.1), ncol=2)
ax[1].grid(axis="y", color="#e5e5e5", lw=0.6); ax[1].set_axisbelow(True)
fig.tight_layout()
fig.savefig(out / "fig_models.png", dpi=150)
