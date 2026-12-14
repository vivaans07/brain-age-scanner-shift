"""Experiments for the three "go deeper" questions. All leave one ABIDE site
out, fit on healthy controls from the other sites, and test at the held-out site.

Option 2 (how many local scans):  run_scan_count
Option 1 (calibrate on patients): run_patient_calibration
Option 3 (age-fair intervals):    run_age_fair
"""
import copy
import zlib

import numpy as np
import pandas as pd
from scipy import stats

from .deep import (BAND_NAMES, SourceFit, band_of, invert, local_only_pac_rank,
                   offset_aware_threshold, split_threshold)
from .features import feature_columns

ALPHA = 0.10
DELTA = 0.10
MIN_TARGET_CONTROLS = 15
MIN_TEST_AFTER_K = 5


def targets_of(df):
    c = df[df.control].site.value_counts()
    return sorted(c[c >= MIN_TARGET_CONTROLS].index)


def _summ(age, lo, hi):
    """Per-draw summary: coverage, width, and coverage per true-age band."""
    cov = (lo <= age) & (age <= hi)
    w = hi - lo
    from scipy.stats import binom
    n = len(age)
    out = dict(n_test=n, coverage=cov.mean(),
               # chance a method with exactly 90% coverage would still score < 85%
               # on this many test scans: the noise floor for "bad draws"
               ref_below85=binom.cdf(np.ceil(0.85 * n) - 1, n, 0.9),
               width=np.median(w) if np.isfinite(w).all() else np.inf,
               infinite=bool(~np.isfinite(w).all()))
    b = band_of(age)
    for i, name in enumerate(BAND_NAMES):
        out[f"n_{name}"] = int((b == i).sum())
        out[f"cov_{name}"] = cov[b == i].mean() if (b == i).any() else np.nan
    return out


# ---------------------------------------------------------------------------
# Option 2: how many healthy local scans are enough?
# ---------------------------------------------------------------------------
K_GRID = [3, 5, 10, 15, 20]


def run_scan_count(df, n_draws=100, seed=0):
    F = feature_columns(df)
    rows = []
    for t in targets_of(df):
        s0 = zlib.crc32(t.encode()) % 997 + seed
        rng = np.random.default_rng(s0)
        ctl = df[df.control]
        src, tgt = ctl[ctl.site != t], ctl[ctl.site == t]
        fit = SourceFit(src, F, seed=s0)
        fit0 = copy.copy(fit).fit_bias(False)
        a = tgt.age.values
        p = fit.predict_log(tgt[F].values)
        r_adj = np.log(a) - p - fit.g(a)        # residual after age correction
        r_raw = np.log(a) - p

        def add(method, k, draw, lo, hi, idx):
            rows.append(dict(site=t, method=method, k=k, draw=draw, **_summ(a[idx], lo, hi)))

        all_idx = np.arange(len(a))
        # Main methods use the plain residual (no age correction): this question is
        # about average coverage, where the age correction only widens intervals.
        # One age-corrected variant is kept for comparison (see run_age_fair).
        q = split_threshold(fit.r_random, ALPHA)
        add("no fix", 0, 0, *invert(p, fit0, 0.0, q), all_idx)
        b0 = fit0.r_minus_g.mean()
        q = split_threshold(fit0.r_minus_g - b0, ALPHA)
        add("site-aware width, no local scans", 0, 0, *invert(p, fit0, b0, q), all_idx)

        for k in K_GRID:
            if len(a) - k < MIN_TEST_AFTER_K:
                continue
            q_plain = split_threshold(fit0.e, ALPHA)
            q_marg = offset_aware_threshold(fit0.e, fit0.e, k, ALPHA, rng=rng)
            q_pac = offset_aware_threshold(fit0.e, fit0.e, k, ALPHA, delta=DELTA, rng=rng)
            q_pac_g = offset_aware_threshold(fit.e, fit.e, k, ALPHA, delta=DELTA, rng=rng)
            rank = local_only_pac_rank(k, ALPHA, DELTA)
            for d in range(n_draws):
                perm = rng.permutation(len(a))
                loc, te = perm[:k], perm[k:]
                b = r_raw[loc].mean()
                add("shift, source width", k, d, *invert(p[te], fit0, b, q_plain), te)
                add("shift, + offset error (average guarantee)", k, d,
                    *invert(p[te], fit0, b, q_marg), te)
                add("shift, 90/90 guarantee", k, d, *invert(p[te], fit0, b, q_pac), te)
                add("shift, 90/90 guarantee, age-corrected", k, d,
                    *invert(p[te], fit, r_adj[loc].mean(), q_pac_g), te)
                # Adaptive: the same k local scans also test the "constant offset"
                # assumption. If their residuals trend with age, switch to the
                # age-corrected interval.
                if k >= 5 and stats.pearsonr(np.log(a[loc]), r_raw[loc])[1] < 0.10:
                    lo, hi = invert(p[te], fit, r_adj[loc].mean(), q_pac_g)
                    switched = True
                else:
                    lo, hi = invert(p[te], fit0, b, q_pac)
                    switched = False
                add("shift, 90/90 guarantee, adaptive", k, d, lo, hi, te)
                rows[-1]["switched"] = switched
                # plus spread check: widen if the local scans scatter more than training scans
                f_used, e_used = (fit, fit.e) if switched else (fit0, fit0.e)
                rr = r_adj[loc] if switched else r_raw[loc]
                ratio = max(1.0, rr.std(ddof=1) / e_used.std()) if k >= 5 else 1.0
                qq = q_pac_g if switched else q_pac
                add("shift, 90/90, adaptive + spread check", k, d,
                    *invert(p[te], f_used, rr.mean(), qq * ratio), te)
                q_loc = split_threshold(r_raw[loc], ALPHA)
                add("local scans only", k, d, *invert(p[te], fit0, 0.0, q_loc), te)
                sl = np.sort(np.abs(r_raw[loc]))
                q_lp = np.inf if rank is None else sl[rank - 1]
                add("local scans only, 90/90 guarantee", k, d, *invert(p[te], fit0, 0.0, q_lp), te)
        print(t, len(a), flush=True)
    return pd.DataFrame(rows)


def scan_count_curve(e, ks=range(1, 41), alpha=ALPHA, delta=DELTA, age=25.0, rng=None):
    """Theory curve: interval width (years, at a given age) needed for each k."""
    rng = rng or np.random.default_rng(0)
    w = lambda q: age * (np.exp(q) - np.exp(-q)) if np.isfinite(q) else np.inf
    out = []
    e_sorted = np.sort(np.abs(e))
    for k in ks:
        r = local_only_pac_rank(k, alpha, delta)
        out.append(dict(k=k,
                        shift_average=w(offset_aware_threshold(e, e, k, alpha, rng=rng)),
                        shift_90_90=w(offset_aware_threshold(e, e, k, alpha, delta=delta, rng=rng)),
                        local_only_90_90=np.inf if r is None else
                        w(np.quantile(e_sorted, r / (k + 1)))))
    return pd.DataFrame(out)


# ---------------------------------------------------------------------------
# Option 1: calibrate on the hospital's own patient scans
# ---------------------------------------------------------------------------
PI_GRID = [0.0, 0.2, 0.4, 0.6, 0.8]      # share of patients with the disease
D_GRID = [3.0, 5.0, 8.0]                 # years the disease adds to brain age
MIN_PATIENTS = 10
K_HEALTHY = 10


def offset_mixture_em(r, sigma, pi_max=0.8, iters=200):
    """Site offset from patient residuals r = log age - prediction, assuming
    a share pi of them have a disease that makes the brain look older (lower r).
    Two normal components with known spread sigma (from the source sites):
    healthy mean b, diseased mean b - delta, delta >= 0. Returns b."""
    b, delta, pi = np.quantile(r, 0.75), max(np.quantile(r, 0.75) - np.quantile(r, 0.25), 1e-3), 0.3
    for _ in range(iters):
        lh = (1 - pi) * np.exp(-0.5 * ((r - b) / sigma) ** 2)
        ld = pi * np.exp(-0.5 * ((r - b + delta) / sigma) ** 2)
        w = lh / np.maximum(lh + ld, 1e-300)            # P(healthy | r)
        pi = min(1 - w.mean(), pi_max)
        b_new = (w * r).sum() / max(w.sum(), 1e-9)
        dis = 1 - w
        delta = max(b_new - (dis * r).sum() / max(dis.sum(), 1e-9), 0.0)
        if abs(b_new - b) < 1e-7:
            b = b_new
            break
        b = b_new
    return b


def patient_offsets(r, e):
    """All label-free (no healthy scans) offset estimators."""
    return {
        "patients, mean": r.mean(),
        "patients, median": np.median(r),
        "patients, upper quartile matched": np.quantile(r, 0.75) - np.quantile(e, 0.75),
        "patients, two-group model": offset_mixture_em(r, e.std()),
    }


def run_patient_calibration(df, n_draws=200, seed=0, disease="uniform", severities=None):
    """disease: "uniform" adds years to the model's output; "aging" and "atrophy"
    change the brain measurements (see disease.py). severities: years for
    uniform/aging, fraction lost for atrophy."""
    from .disease import age_slopes, aging_pattern, atrophy
    sev = severities or {"uniform": D_GRID, "aging": D_GRID, "atrophy": [0.05, 0.10, 0.20]}[disease]
    F = feature_columns(df)
    rows = []
    for t in targets_of(df):
        pat = df[(df.site == t) & ~df.control]
        if len(pat) < MIN_PATIENTS:
            continue
        s0 = zlib.crc32(t.encode()) % 997 + seed
        rng = np.random.default_rng(s0)
        ctl = df[df.control]
        src, tgt = ctl[ctl.site != t], ctl[ctl.site == t]
        fit0 = SourceFit(src, F, seed=s0, age_bias=False)
        slopes = age_slopes(src, F) if disease == "aging" else None
        a_c, a_p = tgt.age.values, pat.age.values
        Xp = pat[F].values
        p_c, p_p0 = fit0.predict_log(tgt[F].values), fit0.predict_log(Xp)
        r_c = np.log(a_c) - p_c
        b_true = r_c.mean()                 # offset as seen on all healthy controls
        q = offset_aware_threshold(fit0.e, fit0.e, K_HEALTHY, ALPHA, rng=rng)
        for dd in sev:
            if disease == "uniform":
                p_sick = np.log(np.exp(p_p0) + dd)
            elif disease == "aging":
                p_sick = fit0.predict_log(aging_pattern(Xp, F, a_p, slopes, dd))
            else:
                p_sick = fit0.predict_log(atrophy(Xp, F, dd))
            # how many years the model actually sees, averaged over patients
            seen = float(np.mean(np.exp(p_sick) - np.exp(p_p0)))
            for pi in PI_GRID:
                if pi == 0 and dd != sev[0]:
                    continue
                for d in range(n_draws):
                    sick = rng.random(len(a_p)) < pi
                    p_p = np.where(sick, p_sick, p_p0)
                    r_p = np.log(a_p) - p_p
                    hc = rng.permutation(len(a_c))
                    ests = {"no fix": 0.0,
                            f"{K_HEALTHY} healthy local scans": r_c[hc[:K_HEALTHY]].mean()}
                    ests.update(patient_offsets(r_p, fit0.e))
                    for name, b in ests.items():
                        test_c = hc[K_HEALTHY:] if "healthy" in name else np.arange(len(a_c))
                        lo_c, hi_c = invert(p_c[test_c], fit0, b, q)
                        lo_p, hi_p = invert(p_p, fit0, b, q)
                        # brain age gap after the offset fix, in years: corrected brain age - age
                        gap = np.exp(p_p + b) - a_p
                        rows.append(dict(
                            site=t, disease=disease, pi=pi, severity=dd if pi > 0 else 0.0,
                            years_seen_by_model=seen if pi > 0 else 0.0,
                            draw=d, method=name, n_patients=len(a_p), n_sick=int(sick.sum()),
                            offset_error=b - b_true,
                            control_coverage=((lo_c <= a_c[test_c]) & (a_c[test_c] <= hi_c)).mean(),
                            # flagged: brain looks older than the interval allows
                            sick_flagged=(a_p[sick] < lo_p[sick]).mean() if sick.any() else np.nan,
                            sick_flagged_either_way=((a_p[sick] < lo_p[sick]) | (a_p[sick] > hi_p[sick])).mean()
                            if sick.any() else np.nan,
                            healthy_patient_flagged=(a_p[~sick] < lo_p[~sick]).mean() if (~sick).any() else np.nan,
                            gap_sick=gap[sick].mean() if sick.any() else np.nan,
                            gap_healthy_patients=gap[~sick].mean() if (~sick).any() else np.nan))
        print(t, len(a_p), flush=True)
    return pd.DataFrame(rows)


# ---------------------------------------------------------------------------
# Option 3: age-fair intervals
# ---------------------------------------------------------------------------
def run_age_fair(df, n_draws=50, seed=0, k=K_HEALTHY):
    """Coverage by true-age band at a new hospital, k healthy local scans used
    for the site offset in every method, so only the shape of the interval differs."""
    F = feature_columns(df)
    rows = []
    for t in targets_of(df):
        s0 = zlib.crc32(t.encode()) % 997 + seed
        rng = np.random.default_rng(s0)
        ctl = df[df.control]
        src, tgt = ctl[ctl.site != t], ctl[ctl.site == t]
        if len(tgt) - k < MIN_TEST_AFTER_K:
            continue
        fit = SourceFit(src, F, seed=s0)
        fit0 = copy.copy(fit).fit_bias(False)
        a = tgt.age.values
        p = fit.predict_log(tgt[F].values)
        r_raw, r_adj = np.log(a) - p, np.log(a) - p - fit.g(a)

        # thresholds, all with the k-scan offset error folded in (average guarantee)
        def per_band(e, band):
            return [offset_aware_threshold(e, e[band == i] if (band == i).sum() >= 10 else e,
                                           k, ALPHA, rng=rng) for i in range(4)]
        q_single0 = offset_aware_threshold(fit0.e, fit0.e, k, ALPHA, rng=rng)
        q_single = offset_aware_threshold(fit.e, fit.e, k, ALPHA, rng=rng)
        # predicted-age bands of the source scans (what Mondrian-by-prediction uses)
        src_pred_age = np.exp(np.log(fit.src_age) - fit.r)
        q_pred_band = per_band(fit0.e, band_of(src_pred_age))
        q_true_band = per_band(fit.e, fit.e_band)
        n_band = np.bincount(fit.e_band, minlength=4)
        for d in range(n_draws):
            perm = rng.permutation(len(a))
            loc, te = perm[:k], perm[k:]
            b0, b = r_raw[loc].mean(), r_adj[loc].mean()

            def add(method, lo, hi):
                rows.append(dict(site=t, draw=d, method=method, **_summ(a[te], lo, hi)))
            add("shift, one width for all ages", *invert(p[te], fit0, b0, q_single0))
            # Mondrian on predicted age: width depends on the scan's predicted band
            qb = np.asarray(q_pred_band)[band_of(np.exp(p[te] + b0))]
            add("shift, width by predicted age", np.exp(p[te] + b0 - qb), np.exp(p[te] + b0 + qb))
            add("age-corrected, one width", *invert(p[te], fit, b, q_single))
            add("age-corrected, width by true age (label-conditional)", *invert(p[te], fit, b, q_true_band))
        print(t, flush=True)
    out = pd.DataFrame(rows)
    out.attrs["source_band_counts"] = n_band.tolist()
    return out


# ---------------------------------------------------------------------------
# Stronger models and CQR
# ---------------------------------------------------------------------------
MODEL_NAMES = ["ridge", "kernel SVR", "gradient boosting", "ridge + boosting average"]


def _oof(make_fn, X, y, groups=None, seed=0, n=5):
    from sklearn.model_selection import GroupKFold, KFold
    out = np.empty(len(y))
    split = GroupKFold(n).split(X, groups=groups) if groups is not None else \
        KFold(n, shuffle=True, random_state=seed).split(X)
    for tr, te in split:
        out[te] = make_fn().fit(X[tr], y[tr]).predict(X[te])
    return out


def run_models(df, n_draws=50, seed=0, k=K_HEALTHY):
    """For each point model: accuracy at familiar vs new sites, how much sites
    shift it, how strongly it pulls toward the mean age, and coverage with no fix
    and with the k-scan shift + 90/90 margin."""
    from .models import make
    F = feature_columns(df)
    rows = []
    for t in targets_of(df):
        s0 = zlib.crc32(t.encode()) % 997 + seed
        ctl = df[df.control]
        src, tgt = ctl[ctl.site != t], ctl[ctl.site == t]
        X, y, g = src[F].values, np.log(src.age.values), src.site.values
        a = tgt.age.values
        for name in MODEL_NAMES:
            rng = np.random.default_rng(s0)
            mk = lambda: make(name)
            m = mk().fit(X, y)
            p = m.predict(tgt[F].values)
            r_rand = y - _oof(mk, X, y, seed=s0)          # familiar-site errors
            r_site = y - _oof(mk, X, y, groups=g)          # new-site errors (source)
            # noise after removing each source site's own offset
            e = r_site - pd.Series(r_site).groupby(g).transform("mean").values
            r_t = np.log(a) - p
            q_nofix = split_threshold(r_rand, ALPHA)
            q_pac = offset_aware_threshold(e, e, k, ALPHA, delta=DELTA, rng=rng)
            covs, widths = [], []
            for d in range(n_draws):
                perm = rng.permutation(len(a))
                loc, te = perm[:k], perm[k:]
                b = r_t[loc].mean()
                lo, hi = np.exp(p[te] + b - q_pac), np.exp(p[te] + b + q_pac)
                covs.append(((lo <= a[te]) & (a[te] <= hi)).mean())
                widths.append(np.median(hi - lo))
            # pull toward the mean age: slope of error on log age within sites
            Lc = np.log(src.age.values) - pd.Series(np.log(src.age.values)).groupby(g).transform("mean").values
            rc = r_site - pd.Series(r_site).groupby(g).transform("mean").values
            rows.append(dict(
                site=t, model=name,
                mae_familiar=np.mean(np.abs(np.exp(y) - np.exp(y - r_rand))),
                mae_new_site=np.mean(np.abs(a - np.exp(p))),
                site_offset=abs(r_t.mean()),
                pull_to_mean=(Lc @ rc) / (Lc @ Lc),
                coverage_no_fix=((np.exp(p - q_nofix) <= a) & (a <= np.exp(p + q_nofix))).mean(),
                coverage_shift_90_90=np.mean(covs),
                width_shift_90_90=np.median(widths)))
        print(t, flush=True)
    return pd.DataFrame(rows)


def run_cqr(df, n_draws=50, seed=0, k=K_HEALTHY):
    """Conformalized quantile regression (Romano et al. 2019) with the k-scan
    site shift, scored by true-age band, next to the age-corrected inversion."""
    from .models import make, make_quantile
    F = feature_columns(df)
    rows = []
    for t in targets_of(df):
        s0 = zlib.crc32(t.encode()) % 997 + seed
        rng = np.random.default_rng(s0)
        ctl = df[df.control]
        src, tgt = ctl[ctl.site != t], ctl[ctl.site == t]
        if len(tgt) - k < MIN_TEST_AFTER_K:
            continue
        X, y, g = src[F].values, np.log(src.age.values), src.site.values
        a, Xt = tgt.age.values, tgt[F].values
        lo_m = lambda: make_quantile(ALPHA / 2)
        hi_m = lambda: make_quantile(1 - ALPHA / 2)
        md_m = lambda: make_quantile(0.5)
        lo_oof, hi_oof, md_oof = _oof(lo_m, X, y, g), _oof(hi_m, X, y, g), _oof(md_m, X, y, g)
        # remove each source site's offset (measured on the median) before scoring,
        # since at the new site the offset is removed by the local scans
        off = pd.Series(y - md_oof).groupby(g).transform("mean").values
        score = np.maximum(lo_oof + off - y, y - hi_oof - off)
        lo_t, hi_t, md_t = lo_m().fit(X, y).predict(Xt), hi_m().fit(X, y).predict(Xt), md_m().fit(X, y).predict(Xt)
        r_md = np.log(a) - md_t
        n_loc = k
        # same offset-error margin as the other methods: score of |e0 - ebar|
        e_md = (y - md_oof) - off
        extra = offset_aware_threshold(e_md, e_md, n_loc, ALPHA, rng=rng) - split_threshold(e_md, ALPHA)
        q = split_threshold(score, ALPHA) + max(extra, 0.0)
        fit = SourceFit(src, F, seed=s0)
        r_adj = np.log(a) - fit.predict_log(Xt) - fit.g(a)
        q_single = offset_aware_threshold(fit.e, fit.e, k, ALPHA, rng=rng)
        p_r = fit.predict_log(Xt)
        for d in range(n_draws):
            perm = rng.permutation(len(a))
            loc, te = perm[:k], perm[k:]
            b = r_md[loc].mean()
            rows.append(dict(site=t, draw=d, method="CQR (boosting quantiles) + shift",
                             **_summ(a[te], np.exp(lo_t[te] + b - q), np.exp(hi_t[te] + b + q))))
            rows.append(dict(site=t, draw=d, method="age-corrected inversion (ridge) + shift",
                             **_summ(a[te], *invert(p_r[te], fit, r_adj[loc].mean(), q_single))))
        print(t, flush=True)
    return pd.DataFrame(rows)


# ---------------------------------------------------------------------------
# ComBat harmonization vs the k-scan output shift
# ---------------------------------------------------------------------------
COMBAT_METHODS = ["no fix", "output shift, average", "output shift, 90/90",
                  "ComBat, no age term", "ComBat, location", "ComBat, location + scale",
                  "ComBat, location + output shift",
                  "ComBat, location + scale, true age (not usable)"]


def _zmodel():
    from sklearn.linear_model import RidgeCV
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler
    return make_pipeline(StandardScaler(), RidgeCV(alphas=np.logspace(-2, 4, 30)))


def _combat_fit(Z, age, site, use_age=True):
    from .harmonize import ComBat
    cb = ComBat(use_age=use_age)
    Zh = cb.fit_transform(Z, age, site)
    return cb, _zmodel().fit(Zh, np.log(age))


def _combat_predict(cb, m, Zk, ak, Zt, variant):
    """Harmonize a site from its k scans (Zk, ages ak), predict log age for Zt."""
    gd = cb.estimate_site(Zk, ak)
    p_loc = m.predict(cb.harmonize(Zt, gd))
    if variant in ("loc", "noage"):
        return p_loc
    if variant == "locshift":
        # whatever offset the harmonized model still has, measured on the same k scans
        return p_loc + (np.log(ak) - m.predict(cb.harmonize(Zk, gd))).mean()
    return m.predict(cb.harmonize(Zt, gd, scale=True, age=np.exp(p_loc)))


def _combat_oof(Z, age, site, k, variant, rng, n_rep=3):
    """Site-grouped out-of-fold residuals where each held-out training site is
    harmonized from k of its own scans, as a new site would be."""
    from sklearn.model_selection import GroupKFold
    res = []
    for tr, te in GroupKFold(5).split(Z, age, site):
        cb, m = _combat_fit(Z[tr], age[tr], site[tr], use_age=variant != "noage")
        for s in np.unique(site[te]):
            i = te[site[te] == s]
            if len(i) <= k:
                continue
            for _ in range(n_rep):
                perm = rng.permutation(i)
                loc, rest = perm[:k], perm[k:]
                if variant == "oracle":
                    gd = cb.estimate_site(Z[loc], age[loc])
                    p = m.predict(cb.harmonize(Z[rest], gd, scale=True, age=age[rest]))
                else:
                    p = _combat_predict(cb, m, Z[loc], age[loc], Z[rest], variant)
                res.append(np.log(age[rest]) - p)
    return np.concatenate(res)


def run_combat(df, n_draws=100, seed=0, k=K_HEALTHY):
    """Does harmonizing the features from k local healthy scans (ComBat) keep
    90% intervals valid at a new site, compared with shifting the output?"""
    from sklearn.model_selection import GroupKFold, KFold
    F = feature_columns(df)
    variants = {"ComBat, no age term": "noage", "ComBat, location": "loc",
                "ComBat, location + scale": "scale",
                "ComBat, location + output shift": "locshift",
                "ComBat, location + scale, true age (not usable)": "oracle"}
    rows = []
    for t in targets_of(df):
        s0 = zlib.crc32(t.encode()) % 997 + seed
        rng = np.random.default_rng(s0)
        ctl = df[df.control]
        src, tgt = ctl[ctl.site != t], ctl[ctl.site == t]
        if len(tgt) - k < MIN_TEST_AFTER_K:
            continue
        Z = np.log1p(np.clip(src[F].values, 0, None))
        Zt = np.log1p(np.clip(tgt[F].values, 0, None))
        age, g, a = src.age.values, src.site.values, tgt.age.values
        y = np.log(age)
        # plain model: no-fix threshold from random folds, offset noise from site folds
        m0 = _zmodel().fit(Z, y)
        p0 = m0.predict(Zt)
        oof_r, oof_s = np.empty_like(y), np.empty_like(y)
        for tr, te in KFold(5, shuffle=True, random_state=s0).split(Z):
            oof_r[te] = _zmodel().fit(Z[tr], y[tr]).predict(Z[te])
        for tr, te in GroupKFold(5).split(Z, y, g):
            oof_s[te] = _zmodel().fit(Z[tr], y[tr]).predict(Z[te])
        r_s = y - oof_s
        e = r_s - pd.Series(r_s).groupby(g).transform("mean").values
        q = {"no fix": split_threshold(y - oof_r, ALPHA),
             "output shift, average": offset_aware_threshold(e, e, k, ALPHA, rng=rng),
             "output shift, 90/90": offset_aware_threshold(e, e, k, ALPHA, delta=DELTA, rng=rng)}
        fits = {}
        for name, v in variants.items():
            q[name] = split_threshold(_combat_oof(Z, age, g, k, v, rng), ALPHA)
            fits[name] = _combat_fit(Z, age, g, use_age=v != "noage")
        for d in range(n_draws):
            perm = rng.permutation(len(a))
            loc, te = perm[:k], perm[k:]
            preds = {"no fix": p0[te]}
            b = (np.log(a[loc]) - p0[loc]).mean()
            preds["output shift, average"] = preds["output shift, 90/90"] = p0[te] + b
            for name, v in variants.items():
                cb, m = fits[name]
                if v == "oracle":
                    gd = cb.estimate_site(Zt[loc], a[loc])
                    preds[name] = m.predict(cb.harmonize(Zt[te], gd, scale=True, age=a[te]))
                else:
                    preds[name] = _combat_predict(cb, m, Zt[loc], a[loc], Zt[te], v)
            for name in COMBAT_METHODS:
                p = preds[name]
                lo, hi = np.exp(p - q[name]), np.exp(p + q[name])
                rows.append(dict(site=t, draw=d, method=name,
                                 mae=np.mean(np.abs(a[te] - np.exp(p))),
                                 offset=np.mean(np.log(a[te]) - p),
                                 **_summ(a[te], lo, hi)))
        print(t, flush=True)
    return pd.DataFrame(rows)
