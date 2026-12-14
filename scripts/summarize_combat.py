"""Tables and figure for ComBat vs output shift -> results/combat/"""
from pathlib import Path

import numpy as np
import pandas as pd

root = Path(__file__).resolve().parents[1]
out = root / "results" / "combat"
c = pd.read_csv(out / "raw_combat.csv.gz")
B = ["<12", "12-18", "18-30", "30+"]
site = c.groupby(["method", "site"], sort=False).agg(cov=("coverage", "mean"),
                                                     short=("coverage", lambda x: (x < 0.85).mean()))
rows = []
for meth, g in c.groupby("method", sort=False):
    s = site.loc[meth]
    d = {"method": meth,
         "coverage (%)": 100 * g.coverage.mean(),
         "worst site (%)": 100 * s["cov"].min(),
         "draws below 85% (%)": 100 * (g.coverage < 0.85).mean(),
         "width (yrs)": g.width.median(),
         "error (yrs)": g.mae.mean(),
         "leftover offset (% of age)": 100 * (np.exp(g.groupby("site").offset.mean().abs()) - 1).mean()}
    for b in B:
        d[b] = 100 * (g[f"cov_{b}"].fillna(0) * g[f"n_{b}"]).sum() / g[f"n_{b}"].sum()
    rows.append(d)
T = pd.DataFrame(rows).set_index("method")
L = ["# ComBat harmonization vs output shift (10 local healthy scans)\n",
     f"{c.site.nunique()} held-out sites, {c.draw.nunique()} random draws of the 10 local scans each. "
     "'Draws below 85%' is the share of draws whose coverage on the remaining scans fell below 85%; "
     "a method with exactly 90% coverage scores about "
     f"{100 * c[c.method == 'no fix'].ref_below85.mean():.0f}% here from test-set noise alone.\n",
     T.iloc[:, :6].round(1).to_markdown() + "\n",
     "## Coverage by true-age band (%)\n", T[B].round(1).to_markdown() + "\n"]
per = site["cov"].unstack(0)[T.index] * 100
L += ["## Coverage per site (%)\n", per.round(0).to_markdown() + "\n"]
(out / "summary.md").write_text("\n".join(L))
print("\n".join(L))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False})
show = [m for m in T.index if "not usable" not in m]
fig, ax = plt.subplots(figsize=(9, 4.6))
for i, m in enumerate(show):
    v = per[m].values
    x = i + np.random.default_rng(i).uniform(-0.12, 0.12, len(v))
    ax.scatter(x, v, s=22, color="#257de0", edgecolor="white", linewidth=1, zorder=3)
    ax.plot([i - 0.25, i + 0.25], [np.mean(v)] * 2, color="#222", lw=2, zorder=4)
ax.axhline(90, color="#777", lw=1, ls="--")
ax.set_xticks(range(len(show)), [m.replace(", ", ",\n").replace(" + ", "\n+ ") for m in show], fontsize=8)
ax.set_ylabel("coverage at each held-out site (%)")
ax.set_ylim(0, 102)
ax.set_title("Each dot is one held-out site; black bar is the mean, dashed line the 90% target", fontsize=10, loc="left")
ax.grid(axis="y", color="#e5e5e5", lw=0.6); ax.set_axisbelow(True)
fig.tight_layout()
fig.savefig(out / "fig_combat.png", dpi=150)
