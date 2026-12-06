"""Turn raw per-scan results into tables (results/*.csv, results/summary.md) and figures."""
import pathlib
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from brainage.conformal import wilson_ci  # noqa: E402

R = ROOT / "results"
cov = pd.read_csv(R / "raw_coverage.csv.gz")
pat = pd.read_csv(R / "raw_patient_test.csv.gz")
cov["finite"] = np.isfinite(cov.width)


def site_table(d):
    """Per-site coverage, averaged over repeats, with a Wilson 95% CI that uses
    the number of distinct test scans at that site (repeats are not independent)."""
    g = d.groupby("site").agg(coverage=("covered", "mean"), rows=("covered", "size"),
                              reps=("rep", "nunique"), median_width=("width", "median"),
                              share_infinite=("finite", lambda x: 1 - x.mean()))
    g["n_test_scans"] = (g.rows / g.reps).round().astype(int)
    ci = [wilson_ci(round(c * n), n) for c, n in zip(g.coverage, g.n_test_scans)]
    g["ci_low"], g["ci_high"] = zip(*ci)
    return g.drop(columns=["rows", "reps"])


# --- Table 1: main comparison, macro-averaged over target sites ------------------
def method_key(r):
    return r.method if r.k == 0 else f"{r.method}, k={r.k}"


cov["label"] = cov.apply(method_key, axis=1)
sites_k20 = set(cov[(cov.method == "local shift") & (cov.k == 20)].site)
lines = []
for subset_name, d in [("all 17 test sites", cov),
                       (f"the {len(sites_k20)} sites with 25+ healthy scans (k up to 20)",
                        cov[cov.site.isin(sites_k20)])]:
    rows = []
    for label, dl in d.groupby("label", sort=False):
        st = site_table(dl)
        rows.append(dict(method=label, sites=len(st),
                         mean_coverage=st.coverage.mean(),
                         worst_site=st.coverage.min(),
                         sites_below_80=(st.coverage < 0.80).sum(),
                         sites_ci_below_90=(st.ci_high < 0.90).sum(),
                         median_width_years=dl.width.median(),
                         share_infinite=1 - dl.finite.mean()))
    t = pd.DataFrame(rows)
    t.to_csv(R / f"table_methods_{'all' if 'all' in subset_name else 'large'}.csv", index=False)
    lines.append(f"### Coverage of 90% intervals, {subset_name}\n")
    tt = t.copy()
    for c in ["mean_coverage", "worst_site", "share_infinite"]:
        tt[c] = (tt[c] * 100).round(1)
    tt["median_width_years"] = tt.median_width_years.round(1)
    lines.append(tt.to_markdown(index=False) + "\n")

# --- Table 2: per-site coverage, no fix vs fixes --------------------------------
keep = ["familiar sites, age-matched", "no fix", "reweighted C=0.01", "reweighted C=0.3",
        "local shift, k=5", "local shift, k=10", "local recalibration, k=10"]
per_site = pd.concat({m: site_table(cov[cov.label == m]).coverage for m in keep}, axis=1)
n_ctl = cov[cov.label == "no fix"].groupby("site").size() / cov.rep.nunique()
per_site.insert(0, "healthy_scans", n_ctl.round().astype(int))
per_site.to_csv(R / "table_per_site.csv")
ps = per_site.copy()
for c in keep:
    ps[c] = (ps[c] * 100).round(0)
lines.append("### Per-site coverage (%), 20 random splits each\n")
lines.append(ps.to_markdown() + "\n")

# --- Table 3: coverage by age band and sex (no fix vs local shift k=10) ---------
cov["age_band"] = pd.cut(cov.age, [0, 12, 18, 30, 100], labels=["<12", "12-18", "18-30", "30+"])
sub = cov[cov.label.isin(["familiar sites", "no fix", "local shift, k=10"])]
band = sub.groupby(["label", "age_band"], observed=True).covered.mean().unstack(0) * 100
sex = sub.groupby(["label", "sex"]).covered.mean().unstack(0) * 100
lines.append("### Coverage by age band and sex (%)\n")
lines.append(pd.concat([band, sex]).round(1).to_markdown() + "\n")

# --- Table 4: patient stress test ------------------------------------------------
pt = pat.groupby(["recalibrated_on", "group"]).agg(
    mean_gap_years=("gap_years", "mean"), share_outside_healthy_interval=("outside", "mean")).round(3)
pt.to_csv(R / "table_patient_test.csv")
lines.append("### Patient stress test: site offset learned from 10 healthy vs 10 autism scans\n")
lines.append(pt.to_markdown() + "\n")

# --- Reweighting diagnostics ----------------------------------------------------
rw = cov[cov.method.str.startswith("reweighted")].groupby("method").agg(
    median_ess=("ess", "median"), share_infinite=("finite", lambda x: 1 - x.mean()))
lines.append("### Reweighting diagnostics (ESS = effective number of calibration scans)\n")
lines.append(rw.round(3).to_markdown() + "\n")

(R / "summary.md").write_text("\n".join(lines))
print("\n".join(lines))

# --- Figure 1: headline -----------------------------------------------------------
# Same 7 large sites throughout so every point is comparable.
large = cov[cov.site.isin(sites_k20)]
ks = [5, 10, 15, 20]


def site_cov(d):
    return d.groupby("site").covered.mean() * 100


fig, axes = plt.subplots(1, 2, figsize=(10, 4.2), sharey=True)
for ax, agg, title in [(axes[0], "mean", "Average over held-out sites"),
                       (axes[1], "min", "Worst held-out site")]:
    for meth, color, name in [("local shift", "#2a6fdb", "Shift by offset of k healthy local scans"),
                              ("local recalibration", "#e07b39", "Recalibrate on k healthy local scans")]:
        kk = [k for k in ks if not (meth == "local recalibration" and k < 9)]
        ys = [getattr(site_cov(large[(large.method == meth) & (large.k == k)]), agg)() for k in kk]
        ax.plot(kk, ys, "o-", color=color, label=name)
    for label, ls, name in [("no fix", "--", "No fix"),
                            ("reweighted C=0.01", ":", "Reweight with unlabeled scans (finite)")]:
        ax.axhline(getattr(site_cov(large[large.label == label]), agg)(), ls=ls, color="gray", label=name)
    ax.axhline(90, color="black", lw=0.8)
    ax.set_title(title, fontsize=10)
    ax.set_xticks(ks)
    ax.set_xlabel("healthy scans from the new site (k)")
axes[0].set_ylabel("coverage of 90% intervals (%)")
axes[1].annotate("k=5: recalibration alone\ngives infinite intervals", (5.2, 84), fontsize=7, color="#e07b39")
axes[0].legend(fontsize=7, loc="lower right")
fig.suptitle(f"Brain age intervals at an unseen scanner (ABIDE, {len(sites_k20)} held-out sites with 25+ healthy scans)",
             fontsize=11)
fig.tight_layout()
fig.savefig(R / "fig_headline.png", dpi=160)

# --- Figure 2: per-site no fix vs local shift k=10 --------------------------------
fig, ax = plt.subplots(figsize=(8, 4.2))
order = per_site.sort_values("no fix").index
x = np.arange(len(order))
ax.bar(x - 0.2, per_site.loc[order, "no fix"] * 100, 0.4, label="No fix", color="#bbbbbb")
ax.bar(x + 0.2, per_site.loc[order, "local shift, k=10"] * 100, 0.4, label="Shift with 10 local healthy scans", color="#2a6fdb")
ax.axhline(90, color="black", lw=0.8)
ax.set_xticks(x)
ax.set_xticklabels(order, rotation=60, ha="right", fontsize=8)
ax.set_ylabel("coverage (%)")
ax.set_ylim(40, 102)
ax.set_title("Coverage at each held-out ABIDE site")
ax.legend(fontsize=8)
fig.tight_layout()
fig.savefig(R / "fig_per_site.png", dpi=160)

# --- Figure 3: reweighting trade-off ----------------------------------------------
fig, ax = plt.subplots(figsize=(5.5, 4))
for m, d in cov[cov.method.str.startswith("reweighted")].groupby("method"):
    ax.scatter((1 - d.finite.mean()) * 100, site_cov(d).mean(), color="#7a4bd1")
    ax.annotate(m.replace("reweighted ", ""), ((1 - d.finite.mean()) * 100, site_cov(d).mean()),
                fontsize=7, xytext=(4, -3), textcoords="offset points")
ax.axhline(90, color="black", lw=0.8)
ax.set_xlabel("intervals that become infinite (%)")
ax.set_ylabel("mean coverage (%)")
ax.set_title("Label-free reweighting: coverage only\ncomes back by giving up on scans")
fig.tight_layout()
fig.savefig(R / "fig_reweighting_tradeoff.png", dpi=160)
