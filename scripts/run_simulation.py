"""Check the guarantees on simulated hospitals where the truth is known.
Usage: python scripts/run_simulation.py [hospitals_per_setting]"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root))
from brainage.deep import SourceFit  # noqa: E402
from brainage.features import feature_columns  # noqa: E402
from brainage.simulate import run  # noqa: E402

n_hosp = int(sys.argv[1]) if len(sys.argv) > 1 else 2000
out = root / "results" / "simulation"
out.mkdir(parents=True, exist_ok=True)
df = pd.read_csv(root / "data" / "features.csv")
ctl = df[df.control]
fit = SourceFit(ctl, feature_columns(df), age_bias=False)
sd = pd.Series(fit.e).groupby(fit.src_site).agg(["std", "count"])
sd = sd[sd["count"] >= 10]
scales = (sd["std"] / fit.e.std()).values
r = run(fit.e, scales, n_hosp=n_hosp)
r.to_csv(out / "simulation.csv", index=False)

L = ["# Simulated hospitals: do the guarantees hold?\n",
     f"{n_hosp} simulated hospitals per setting. Noise is resampled from real out-of-site residuals; "
     "each hospital gets an offset with ABIDE's between-site spread. Coverage at each hospital is "
     "computed exactly from 20,000 draws of its noise. A 90/90 method should leave at most 10% of "
     "hospitals below 90%.\n",
     "Real ABIDE sites' noise width relative to the pooled width: "
     + ", ".join(f"{s} {v:.2f}" for s, v in (sd["std"] / fit.e.std()).sort_values().items()) + "\n"]
for scen, g in r.groupby("scenario", sort=False):
    t = g.pivot(index="method", columns="k", values="share_hospitals_below_90") * 100
    a = g.pivot(index="method", columns="k", values="average_coverage") * 100
    L.append(f"## {scen}\n")
    L.append("Share of hospitals below 90% coverage (%), by number of local scans k\n")
    L.append(t.round(1).to_markdown() + "\n")
    L.append("Average coverage (%)\n")
    L.append(a.round(1).to_markdown() + "\n")
(out / "summary.md").write_text("\n".join(L))

C = {"shift, 90/90 guarantee": "#f47230", "shift, 90/90 + local spread check": "#f2a600",
     "local scans only, 90/90": "#00b894", "shift, average guarantee": "#257de0"}
scen = list(r.scenario.unique())
fig, ax = plt.subplots(1, len(scen), figsize=(4 * len(scen), 3.8), sharey=True)
for i, s in enumerate(scen):
    g = r[r.scenario == s]
    for m, col in C.items():
        h = g[g.method == m]
        ax[i].plot(h.k, 100 * h.share_hospitals_below_90, "o-", color=col, ms=7, lw=2, label=m)
    ax[i].axhline(10, color="#191919", lw=0.8)
    ax[i].set(title=s, xlabel="Healthy local scans (k)", xscale="log", xticks=[3, 5, 10, 22, 40],
              xticklabels=["3", "5", "10", "22", "40"], ylim=(-2, 102))
    ax[i].title.set_fontsize(9)
    ax[i].spines[["top", "right"]].set_visible(False)
    ax[i].grid(color="#e6e6e6", lw=0.6)
ax[0].set_ylabel("Hospitals below 90% coverage (%)")
ax[0].legend(frameon=False, fontsize=8, loc="upper left", bbox_to_anchor=(0, -0.2), ncol=4)
fig.tight_layout()
fig.savefig(out / "fig_simulation.png", dpi=150, bbox_inches="tight")
print("\n".join(L))
