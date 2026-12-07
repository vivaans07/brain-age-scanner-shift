"""Quick pilots for five 'go deeper' directions. Not the final experiments.
Usage: python pilots/pilots.py [REPS]"""
import pathlib, sys, zlib, warnings
warnings.filterwarnings("ignore")
ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import numpy as np, pandas as pd
from scipy import stats
from sklearn.model_selection import train_test_split, cross_val_predict, StratifiedKFold
from sklearn.linear_model import RidgeCV, LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import roc_auc_score
from brainage.features import feature_columns
from brainage.model import BrainAgeModel, _log1p_clip
from brainage.conformal import conformal_quantile

ALPHA = 0.1
REPS = int(sys.argv[1]) if len(sys.argv) > 1 else 10
df = pd.read_csv(ROOT / "data" / "features.csv"); F = feature_columns(df)
ctl = df[df.control]; cnt = ctl.site.value_counts()
TARGETS = sorted(cnt[cnt >= 15].index)
BANDS = [0, 12, 18, 30, 100]
band = lambda a: np.digitize(a, BANDS[1:-1])

A, B, C, D, E = [], [], [], [], []
for t in TARGETS:
    for rep in range(REPS):
        seed = 1000 * rep + zlib.crc32(t.encode()) % 997
        rng = np.random.default_rng(seed)
        src = ctl[ctl.site != t]; tc = ctl[ctl.site == t]; tp = df[(df.site == t) & ~df.control]
        tr, rest = train_test_split(src, test_size=0.5, stratify=src.site, random_state=seed)
        cal, held = train_test_split(rest, test_size=0.4, random_state=seed)
        m = BrainAgeModel().fit(tr[F].values, tr.age.values)
        cp, hp, tgp = (m.predict_log(d[F].values) for d in (cal, held, tc))
        cr = np.log(cal.age.values) - cp
        tr_res = np.log(tc.age.values) - tgp
        ya, yt = np.log(cal.age.values), np.log(tc.age.values)

        # ---------- A: age-fair intervals ----------
        # difficulty model: out-of-fold |residual| on train, regressed on predicted log age (quadratic)
        oof = cross_val_predict(m.m, tr[F].values, np.log(tr.age.values), cv=5)
        ar = np.abs(np.log(tr.age.values) - oof)
        P = lambda p: np.c_[p, p ** 2]
        sig = RidgeCV().fit(P(oof), np.log(ar + 1e-3))
        s_of = lambda p: np.exp(sig.predict(P(p)))
        def evaluate(name, lo, hi, ages, kk=0):
            for a, l, h in zip(ages, lo, hi):
                A.append(dict(site=t, rep=rep, method=name, k=kk, age=a, cov=l <= a <= h, width=h - l))
        for shift_name, off, idx in [("none", 0.0, np.arange(len(tc)))] + (
                [("shift10", None, None)] if len(tc) >= 15 else []):
            if shift_name == "shift10":
                perm = rng.permutation(len(tc)); loc, idx = perm[:10], perm[10:]
                off = tr_res[loc].mean()
            p = tgp[idx] + off; ages = tc.age.values[idx]
            q = conformal_quantile(np.abs(cr), ALPHA)
            evaluate(f"split/{shift_name}", np.exp(p - q), np.exp(p + q), ages)
            qn = conformal_quantile(np.abs(cr) / s_of(cp), ALPHA)
            evaluate(f"normalized/{shift_name}", np.exp(p - qn * s_of(p)), np.exp(p + qn * s_of(p)), ages)
            # Mondrian by predicted-age band (bands use prediction, not true age)
            bc, bt = band(np.exp(cp)), band(np.exp(p))
            qm = np.array([conformal_quantile(np.abs(cr[bc == b]), ALPHA) for b in range(4)])
            evaluate(f"mondrian/{shift_name}", np.exp(p - qm[bt]), np.exp(p + qm[bt]), ages)

        # ---------- B: how many local healthy scans ----------
        for k in [10, 20, 30]:
            if len(tc) - k < 5: continue
            perm = rng.permutation(len(tc)); loc, te = perm[:k], perm[k:]
            ql = conformal_quantile(np.abs(tr_res[loc]), ALPHA)
            # conditional coverage of this calibration draw, measured on ALL other target controls
            B.append(dict(site=t, rep=rep, k=k, method="local recal", cov=np.mean(np.abs(tr_res[te]) <= ql)))
            b = tr_res[loc].mean(); qs = conformal_quantile(np.abs(cr), ALPHA)
            B.append(dict(site=t, rep=rep, k=k, method="local shift", cov=np.mean(np.abs(tr_res[te] - b) <= qs)))
            # shift + inflation for offset-estimation error: widen by z * s / sqrt(k)
            s = tr_res[loc].std(ddof=1)
            qi = qs + 1.645 * s / np.sqrt(k)
            B.append(dict(site=t, rep=rep, k=k, method="shift + inflation", cov=np.mean(np.abs(tr_res[te] - b) <= qi)))
        for k in [5, 10]:
            if len(tc) - k < 5: continue
            perm = rng.permutation(len(tc)); loc, te = perm[:k], perm[k:]
            b = tr_res[loc].mean(); qs = conformal_quantile(np.abs(cr), ALPHA)
            s = tr_res[loc].std(ddof=1); qi = qs + 1.645 * s / np.sqrt(k)
            B.append(dict(site=t, rep=rep, k=k, method="shift + inflation", cov=np.mean(np.abs(tr_res[te] - b) <= qi)))

        # ---------- C: can unlabeled scans warn you? (rep 0 only) ----------
        if rep == 0:
            Z = np.vstack([src[F].values, df[df.site == t][F].values]); d = np.r_[np.zeros(len(src)), np.ones((df.site == t).sum())]
            clf = make_pipeline(StandardScaler(), LogisticRegression(C=0.1, max_iter=5000))
            auc = roc_auc_score(d, cross_val_predict(clf, np.log1p(np.clip(Z, 0, None)), d, cv=StratifiedKFold(5, shuffle=True, random_state=0), method="predict_proba")[:, 1])
            # unlabeled: distance of target predicted-age distribution from source predictions (KS)
            ks = stats.ks_2samp(m.predict_log(df[df.site == t][F].values), cp).statistic
            # what you'd see with ages of ALL local scans (patients too): mean residual (= offset estimate)
            all_t = df[df.site == t]
            off_all = np.mean(np.log(all_t.age.values) - m.predict_log(all_t[F].values))
            C.append(dict(site=t, domain_auc=auc, pred_ks=ks, abs_offset_using_patient_ages=abs(off_all),
                          coverage_no_fix=np.mean(np.abs(tr_res) <= conformal_quantile(np.abs(cr), ALPHA))))

        # ---------- D: harmonize features with k local healthy scans (ComBat-style, location only) ----------
        if len(tc) >= 15:
            perm = rng.permutation(len(tc)); loc, te = perm[:10], perm[10:]
            Ls = _log1p_clip(src[F].values); Lt = _log1p_clip(tc[F].values)
            age_s = np.log(src.age.values)[:, None]
            Xa = np.c_[age_s, age_s ** 2, (src.sex == "F").values[:, None]]
            beta = np.linalg.lstsq(np.c_[np.ones(len(Xa)), Xa], Ls, rcond=None)[0]
            def resid(L, ages, sex):
                xa = np.c_[np.ones(len(ages)), np.log(ages), np.log(ages) ** 2, sex]
                return L - xa @ beta
            gamma = resid(Lt[loc], tc.age.values[loc], (tc.sex.values[loc] == "F")).mean(0)
            Xh = np.expm1(Lt[te] - gamma)  # back to the original scale for the model
            ph = m.predict_log(Xh); qs = conformal_quantile(np.abs(cr), ALPHA)
            D.append(dict(site=t, rep=rep, method="harmonize features (k=10)", cov=np.mean(np.abs(yt[te] - ph) <= qs),
                          mae=np.mean(np.abs(np.exp(ph) - tc.age.values[te]))))
            b = tr_res[loc].mean()
            D.append(dict(site=t, rep=rep, method="shift output (k=10)", cov=np.mean(np.abs(tr_res[te] - b) <= qs),
                          mae=np.mean(np.abs(np.exp(tgp[te] + b) - tc.age.values[te]))))
            D.append(dict(site=t, rep=rep, method="no fix", cov=np.mean(np.abs(tr_res[te]) <= qs),
                          mae=np.mean(np.abs(np.exp(tgp[te]) - tc.age.values[te]))))

        # ---------- E: calibrate on patients only (ages known), some with a real disease effect ----------
        if len(tp) >= 15 and len(tc) >= 10:
            pres = np.log(tp.age.values) - m.predict_log(tp[F].values)
            for frac in [0.3, 0.6]:
                for gap in [5.0]:
                    sick = rng.random(len(tp)) < frac
                    # disease makes the brain look `gap` years older: predicted age rises by gap
                    pr = pres.copy(); pr[sick] = np.log(tp.age.values[sick]) - np.log(np.exp(np.log(tp.age.values[sick]) - pres[sick]) + gap)
                    true_off = tr_res.mean()
                    qs = conformal_quantile(np.abs(cr), ALPHA)
                    ests = {"healthy controls, mean (k=10)": tr_res[rng.permutation(len(tc))[:10]].mean(),
                            "patients, mean": pr.mean(), "patients, median": np.median(pr),
                            # disease only pushes residual down (brain older), so the upper part of the
                            # residual distribution is mostly healthy-looking: use the 70th percentile
                            # minus the healthy residual spread's 70th-percentile offset from its mean
                            "patients, upper-quantile": np.quantile(pr, 0.7) - np.quantile(cr - cr.mean(), 0.7)}
                    for name, est in ests.items():
                        gap_sick = np.exp(np.log(tp.age.values[sick]) - pr[sick] + est) - tp.age.values[sick]  # predicted - true, after correction
                        flagged = np.abs(pr[sick] - est) > qs
                        E.append(dict(site=t, rep=rep, frac=frac, method=name, offset_error=est - true_off,
                                      ctl_cov=np.mean(np.abs(tr_res - est) <= qs),
                                      sick_gap_years=np.mean(gap_sick), sick_flagged=np.mean(flagged)))

out = ROOT / "pilots" / "out"; out.mkdir(exist_ok=True)
A, B, C, D, E = map(pd.DataFrame, (A, B, C, D, E))
for n, d in zip("ABCDE", (A, B, C, D, E)): d.to_csv(out / f"pilot_{n}.csv", index=False)
pd.set_option("display.width", 200)
A["band"] = pd.cut(A.age, BANDS, labels=["<12", "12-18", "18-30", "30+"])
print("A: coverage % by age band (all sites pooled) and site-level summary")
t1 = A.groupby(["method", "band"], observed=True)["cov"].mean().unstack() * 100
sc = A.groupby(["method", "site"])["cov"].mean().groupby("method")
t1["mean_site"] = sc.mean() * 100; t1["worst_site"] = sc.min() * 100
t1["median_width"] = A.groupby("method").width.median()
print(t1.round(1))
print("\nB: per-draw coverage of target controls; share of draws below 85%")
print(B.groupby(["method", "k"])["cov"].agg(mean="mean", p10=lambda x: x.quantile(0.1), share_below_85=lambda x: (x < 0.85).mean()).round(3))
for k in [10, 20, 30]:
    r = int(np.ceil((k + 1) * 0.9)); print(f"  theory (exchangeable), k={k}: coverage ~ Beta({r},{k + 1 - r}); P(cov<0.85) = {stats.beta.cdf(0.85, r, k + 1 - r):.3f}, 10th pct = {stats.beta.ppf(0.1, r, k + 1 - r):.3f}")
print("\nC: unlabeled warning signals vs actual coverage at each new site (Spearman across sites)")
print(C.round(3).to_string(index=False))
for col in ["domain_auc", "pred_ks", "abs_offset_using_patient_ages"]:
    print(f"  {col}: rho = {stats.spearmanr(C[col], C["coverage_no_fix"]).statistic:.2f}")
print("\nD: harmonizing features vs shifting the output, 10 local healthy scans")
s = D.groupby(["method", "site"]).agg(cov=("cov", "mean"), mae=("mae", "mean")).groupby("method")
print(pd.DataFrame({"mean_cov": s["cov"].mean(), "worst_cov": s["cov"].min(), "mae": s["mae"].mean()}).round(3))
print("\nE: calibrating on patients only (simulated: a share of patients have a +5-year brain age gap)")
print(E.groupby(["frac", "method"]).agg(abs_offset_err_yr=("offset_error", lambda x: np.mean(np.abs(x)) * 15), ctl_cov=("ctl_cov", "mean"),
                                         sick_gap_years=("sick_gap_years", "mean"), sick_flagged=("sick_flagged", "mean")).round(3))
