"""Tables and figures for the three second-stage experiments -> results/deep/."""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy.stats import spearmanr  # noqa: E402

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root))
from brainage.deep import SourceFit, min_local_scans_pac  # noqa: E402
from brainage.deep_experiments import ALPHA, DELTA, scan_count_curve  # noqa: E402
from brainage.features import feature_columns  # noqa: E402

out = root / "results" / "deep"
C = ["#257de0", "#f47230", "#00b894", "#f2a600", "#6a4ce2", "#ec4647"]
GRAY = "#666666"
plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
                     "grid.color": "#e6e6e6", "grid.linewidth": 0.6, "axes.edgecolor": "#999999",
                     "font.size": 10, "lines.linewidth": 2})
BANDS = ["<12", "12-18", "18-30", "30+"]
pct = lambda x: f"{100 * x:.1f}"
L = ["# Second-stage results\n",
     "All numbers: leave one ABIDE site out, train on healthy controls from the other sites, "
     "test at the held-out site. Target coverage is 90%.\n"]


def site_table(r, keys):
    g = r.groupby(keys + ["site"]).coverage.mean().reset_index()
    a = g.groupby(keys).coverage.agg(mean="mean", worst="min")
    return a


# ---------------------------------------------------------------------------
# Option 2: how many local scans
# ---------------------------------------------------------------------------
s = pd.read_csv(out / "raw_scan_count.csv.gz")
s["below85"] = s.coverage < 0.85
k_sites = s[s.k == 10].site.unique()                   # every site has 15+ controls, so k up to 10 is shared
L.append("## 1. How many healthy local scans are enough?\n")
L.append(f"Local-only calibration needs {min_local_scans_pac(ALPHA, DELTA)} scans before it can promise "
         f"90% coverage with 90% confidence (order-statistic bound, Vovk 2012), and 9 scans for an average 90%.\n")
for k in [5, 10]:
    m = s[s.k.isin([0, k])]
    t = site_table(m, ["method"])
    t["share of draws below 85%"] = m.groupby("method").below85.mean()
    t["noise floor for that share"] = m.groupby("method").ref_below85.mean()
    t["median width (yrs)"] = m.groupby("method").width.median()
    t = t.sort_values("worst")
    L.append(f"### k = {k} local healthy scans ({m.site.nunique()} sites, 200 random draws of the local scans per site)\n")
    L.append((t * [100, 100, 100, 100, 1]).round(1).to_markdown() + "\n")
L.append("The noise floor is the share a method with exactly 90% coverage would still show, "
         "because each site has only a handful of test scans.\n")
sw = s[(s.method == "shift, 90/90 guarantee, adaptive") & (s.k == 10)].groupby("site").switched.mean()
L.append("Share of draws where the adaptive method switched to the age-corrected interval (k=10): "
         + ", ".join(f"{a} {100 * b:.0f}%" for a, b in sw.sort_values(ascending=False).items()) + "\n")

# theory curve uses noise from all sites pooled
df = pd.read_csv(root / "data" / "features.csv")
fit0 = SourceFit(df[df.control], feature_columns(df), age_bias=False)
curve = scan_count_curve(fit0.e, ks=range(1, 31), age=15.0)
curve.to_csv(out / "table_scan_count_theory.csv", index=False)

fig, ax = plt.subplots(1, 2, figsize=(13, 4))
c2 = curve.replace(np.inf, np.nan)
ax[0].plot(c2.k, c2.shift_average, color=C[0], label="Shift, average guarantee")
ax[0].plot(c2.k, c2.shift_90_90, color=C[1], label="Shift, 90/90 guarantee")
ax[0].plot(c2.k, c2.local_only_90_90, color=C[2], label="Local scans only, 90/90 guarantee")
ax[0].axvline(min_local_scans_pac(ALPHA, DELTA) - 0.5, color=C[2], ls=":", lw=1)
ax[0].set(xlabel="Healthy local scans (k)", ylabel="Interval width at age 15 (years)",
          title="Width the guarantee costs", ylim=(0, None))
ax[0].legend(frameon=False)
meths = [("no fix", GRAY, "No fix"), ("shift, source width", C[0], "Shift, source width"),
         ("shift, 90/90 guarantee", C[1], "Shift, 90/90 guarantee"),
         ("shift, 90/90 guarantee, adaptive", C[3], "Shift, 90/90, adaptive age check"),
         ("local scans only", C[2], "Local scans only")]
ss = s[s.site.isin(k_sites) & (s.k <= 10)]
for meth, col, name in meths:
    sub = ss[ss.method == meth]
    if meth == "no fix":
        ax[1].axhline(sub.groupby("site").coverage.mean().min() * 100, color=col, ls="--", lw=1.2, label=name)
        continue
    g = sub.groupby(["k", "site"]).coverage.mean().groupby("k").min() * 100
    inf = sub.groupby("k").infinite.mean()
    g = g[inf < 0.5]
    ax[1].plot(g.index, g.values, "o-", color=col, ms=8, label=name)
ax[1].axhline(90, color="#191919", lw=0.8)
ax[1].set(xlabel="Healthy local scans (k)", ylabel="Coverage at the worst site (%)",
          title=f"Worst of {len(k_sites)} new sites", ylim=(55, 101), xticks=[3, 5, 10])
ax[1].legend(frameon=False, fontsize=8, loc="upper left", bbox_to_anchor=(1.0, 1.0))
fig.tight_layout()
fig.savefig(out / "fig_scan_count.png", dpi=150)

# ---------------------------------------------------------------------------
# Option 1: patients
# ---------------------------------------------------------------------------
p = pd.read_csv(out / "raw_patient_calibration.csv.gz")
p["abs_offset_error_pct"] = 100 * (np.exp(p.offset_error.abs()) - 1)
L.append("## 2. Calibrating on the hospital's own patient scans\n")
L.append(f"{p.site.nunique()} sites with at least 10 autism scans. A share of the patients gets a "
         "simulated disease that makes the brain look older; no healthy scans are used.\n")
for dd in [3.0, 5.0, 8.0]:
    m = p[(p.disease_years == dd) | (p.pi == 0)]
    g = m.groupby(["pi", "method"]).agg(**{"offset error (%)": ("abs_offset_error_pct", "mean"),
                                         "control coverage": ("control_coverage", "mean"),
                                         "sick flagged": ("sick_flagged", "mean"),
                                         "sick minus healthy patient gap (yrs)": ("gap_sick", "mean")})
    g["sick minus healthy patient gap (yrs)"] -= m.groupby(["pi", "method"]).gap_healthy_patients.mean()
    g["worst-site control coverage"] = m.groupby(["pi", "method", "site"]).control_coverage.mean().groupby(["pi", "method"]).min()
    for col in ["control coverage", "sick flagged", "worst-site control coverage"]:
        g[col] *= 100
    L.append(f"### Disease adds {dd:g} years\n")
    L.append(g.round(1).to_markdown() + "\n")

# warning sign without labels: offset estimated from patients vs coverage of no fix
nofix = s[s.method == "no fix"].groupby("site").coverage.mean()
p0 = p[p.pi == 0].groupby(["site", "method"]).offset_error.mean().unstack()
# offset_error = estimate - true offset, and the "no fix" estimate is 0, so
# estimate = error(method) - error(no fix)
b_pat = (p0["patients, upper quartile matched"] - p0["no fix"]).abs()
j = pd.concat([nofix.rename("cov"), b_pat.rename("b")], axis=1).dropna()
rho = spearmanr(j["cov"], j["b"])[0]
L.append(f"Warning sign with no healthy scans: size of the offset estimated from patients vs no-fix "
         f"coverage across {len(j)} sites, Spearman rho = {rho:.2f}.\n")

fig, ax = plt.subplots(1, 2, figsize=(11, 4))
m = p[(p.disease_years == 5.0) | (p.pi == 0)]
pm = [("no fix", GRAY, "No fix"), ("10 healthy local scans", "#191919", "10 healthy local scans"),
      ("patients, mean", C[0], "Patients, mean"), ("patients, median", C[1], "Patients, median"),
      ("patients, upper quartile matched", C[2], "Patients, upper quartile matched"),
      ("patients, two-group model", C[3], "Patients, two-group model")]
for meth, col, name in pm:
    g = m[m.method == meth].groupby("pi")
    ls = "--" if meth in ("no fix", "10 healthy local scans") else "-"
    ax[0].plot(sorted(m.pi.unique()), g.abs_offset_error_pct.mean(), "o" + ls,
               color=col, ms=7, label=name)
    ax[1].plot(sorted(m.pi.unique()), 100 * g.control_coverage.mean(), "o" + ls, color=col, ms=7, label=name)
ax[0].set(xlabel="Share of patients with the disease", ylabel="Error in the site offset (% of age)",
          title="How far off the offset is (disease adds 5 years)")
ax[1].axhline(90, color="#191919", lw=0.8)
ax[1].set(xlabel="Share of patients with the disease", ylabel="Coverage on healthy controls (%)",
          title="Coverage that results", ylim=(70, 95))
ax[0].legend(frameon=False, fontsize=8)
fig.tight_layout()
fig.savefig(out / "fig_patient_calibration.png", dpi=150)

# ---------------------------------------------------------------------------
# Option 3: age-fair
# ---------------------------------------------------------------------------
a = pd.read_csv(out / "raw_age_fair.csv.gz")
L.append("## 3. Age-fair intervals\n")
L.append("Every method uses the same 10 healthy local scans for the site offset; only the interval shape differs.\n")
rows = []
for meth, g in a.groupby("method", sort=False):
    d = {"method": meth, "overall": 100 * g.coverage.mean(), "median width (yrs)": g.width.median()}
    for b in BANDS:
        d[b] = 100 * (g[f"cov_{b}"].fillna(0) * g[f"n_{b}"]).sum() / g[f"n_{b}"].sum()
    rows.append(d)
at = pd.DataFrame(rows).set_index("method")
ncount = {b: int(a[a.method == a.method.iloc[0]][f"n_{b}"].sum() / a.draw.nunique()) for b in BANDS}
L.append(at.round(1).to_markdown() + "\n")
L.append("Test scans per draw, summed over sites: " + ", ".join(f"{b}: {n}" for b, n in ncount.items()) + "\n")

fig, ax = plt.subplots(figsize=(8, 5))
w = 0.2
for i, (meth, row) in enumerate(at.iterrows()):
    x = np.arange(4) + (i - 1.5) * w
    ax.bar(x, [row[b] for b in BANDS], w * 0.9, color=C[i], label=meth)
ax.axhline(90, color="#191919", lw=0.8)
ax.set_xticks(range(4), [f"{b}\n(n={ncount[b]})" for b in BANDS])
ax.set(ylabel="Coverage (%)", xlabel="True age band (scans per draw)", ylim=(40, 100),
       title="Coverage by age at a new site (10 local scans)")
ax.legend(frameon=False, fontsize=8, loc="upper center", bbox_to_anchor=(0.5, -0.25), ncol=2)
fig.tight_layout()
fig.savefig(out / "fig_age_fair.png", dpi=150)

(out / "summary.md").write_text("\n".join(L))
print("\n".join(L))
