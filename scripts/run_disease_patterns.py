"""Patient calibration when the disease changes brain measurements, not the output.
Usage: python scripts/run_disease_patterns.py [draws]"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root))
from brainage import deep_experiments as X  # noqa: E402

out = root / "results" / "disease"
out.mkdir(parents=True, exist_ok=True)
if len(sys.argv) > 1 and sys.argv[1] == "summary":      # re-summarize saved results
    r = pd.read_csv(out / "raw_disease_patterns.csv.gz")
    draws = int(r.draw.max() + 1)
else:
    draws = int(sys.argv[1]) if len(sys.argv) > 1 else 100
    df = pd.read_csv(root / "data" / "features.csv")
    r = pd.concat([X.run_patient_calibration(df, n_draws=draws, disease=kind)
                   for kind in ["uniform", "aging", "atrophy"]], ignore_index=True)
    r.to_csv(out / "raw_disease_patterns.csv.gz", index=False)

r["offset_error_pct"] = 100 * (np.exp(r.offset_error.abs()) - 1)
label = {"uniform": "adds {:g} years to the output", "aging": "{:g} years of normal aging in the measurements",
         "atrophy": "Alzheimer's-like atrophy, {:.0%} regional loss"}
L = ["# Patient calibration with disease in the brain measurements\n",
     f"{r.site.nunique()} sites, {draws} draws per setting. 'Years the model sees' is the average "
     "increase in predicted age for a sick patient.\n"]
seen = r[r.pi > 0].groupby(["disease", "severity"]).years_seen_by_model.mean()
L.append("## How many years the model sees\n")
L.append(seen.round(2).rename("years seen").to_frame().to_markdown() + "\n")
M = ["10 healthy local scans", "patients, mean", "patients, upper quartile matched", "patients, two-group model"]
for kind in ["aging", "atrophy"]:
    g = r[(r.disease == kind) & r.method.isin(M)]
    sev_max = g.severity.max()
    g = g[(g.severity == sev_max) | (g.pi == 0)]
    t = g.groupby(["pi", "method"]).agg(**{"offset error (%)": ("offset_error_pct", "mean"),
                                         "control coverage (%)": ("control_coverage", "mean"),
                                         "sick flagged, either side (%)": ("sick_flagged_either_way", "mean")})
    t["control coverage (%)"] *= 100
    t["sick flagged, either side (%)"] *= 100
    L.append(f"## Disease: {label[kind].format(sev_max)}\n")
    L.append(t.round(1).to_markdown() + "\n")
# Rule: the patient mean's offset bias grows in step with share sick x years seen.
# Bias is measured against the same estimator with nobody sick, site by site.
m = r[r.method == "patients, mean"]
base = m[m.pi == 0].groupby(["disease", "site"]).offset_error.mean()
m = m[m.pi > 0].copy()
m["extra_bias"] = -(m.offset_error - base.reindex(list(zip(m.disease, m.site))).values)
rule = m.groupby(["disease", "severity", "pi"]).agg(extra=("extra_bias", "mean"),
                                                     seen=("years_seen_by_model", "mean"))
rule["extra bias (% of age)"] = 100 * rule.extra
rule["share sick x years seen"] = rule.index.get_level_values("pi") * rule.seen
fitk = np.polyfit(rule["share sick x years seen"], rule["extra bias (% of age)"], 1)
L.append("## Rule: extra offset bias of the patient mean vs share sick x years the model sees\n")
L.append(f"A straight line fits it: bias (% of age) = {fitk[0]:.2f} x (share sick x years seen) "
         f"+ {fitk[1]:.2f}, r = {np.corrcoef(rule['share sick x years seen'], rule['extra bias (% of age)'])[0, 1]:.3f}.\n")
L.append(rule[["extra bias (% of age)", "share sick x years seen"]].round(2).to_markdown() + "\n")
(out / "summary.md").write_text("\n".join(L))

fig, ax = plt.subplots(1, 3, figsize=(13, 3.8), sharey=True)
cols = {"10 healthy local scans": "#191919", "patients, mean": "#257de0",
        "patients, upper quartile matched": "#00b894", "patients, two-group model": "#f2a600"}
for i, kind in enumerate(["uniform", "aging", "atrophy"]):
    g = r[(r.disease == kind)]
    sev_max = g.severity.max()
    g = g[(g.severity == sev_max) | (g.pi == 0)]
    for meth, c in cols.items():
        h = g[g.method == meth].groupby("pi").control_coverage.mean() * 100
        ax[i].plot(h.index, h.values, "o-" if "patients" in meth else "o--", color=c, ms=7, lw=2, label=meth)
    ax[i].axhline(90, color="#191919", lw=0.8)
    ax[i].set(title=label[kind].format(sev_max), xlabel="Share of patients with the disease", ylim=(40, 96))
    ax[i].title.set_fontsize(9)
    ax[i].spines[["top", "right"]].set_visible(False)
    ax[i].grid(color="#e6e6e6", lw=0.6)
ax[0].set_ylabel("Coverage on healthy controls (%)")
ax[0].legend(frameon=False, fontsize=8, loc="lower left")
fig.tight_layout()
fig.savefig(out / "fig_disease_patterns.png", dpi=150)
print("\n".join(L))
