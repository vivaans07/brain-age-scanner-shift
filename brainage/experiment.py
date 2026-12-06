"""Leave-one-site-out experiment: train on healthy controls from all other
ABIDE sites, then check whether 90% conformal intervals still hold at the
held-out site, with and without each fix."""
import zlib

import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split

from .conformal import conformal_quantile, domain_weights, effective_sample_size, weighted_quantile
from .features import feature_columns
from .model import BrainAgeModel

ALPHA = 0.10
K_LOCAL = [5, 10, 15, 20, 30]
MIN_TARGET_CONTROLS = 15
MIN_TEST_AFTER_K = 5
WEIGHT_C = [0.003, 0.01, 0.03, 0.1, 0.3, 1.0]
HYBRID_C = 0.01


def _interval(pred_log, q):
    return np.exp(pred_log - q), np.exp(pred_log + q)


def _record(rows, site, rep, method, k, ages, sexes, lo, hi, extra=None):
    for a, s, l, h in zip(ages, sexes, lo, hi):
        r = dict(site=site, rep=rep, method=method, k=k, age=a, sex=s,
                 covered=bool(l <= a <= h), width=float(h - l))
        if extra:
            r.update(extra)
        rows.append(r)


def run_site(df, target, rep, rng_seed):
    F = feature_columns(df)
    ctl = df[df.control]
    src = ctl[ctl.site != target]
    tgt_ctl = df[(df.site == target) & df.control]
    tgt_pat = df[(df.site == target) & ~df.control]
    tgt_all = df[df.site == target]

    # Source split: 50% train, 30% calibration, 20% held-in test (stratified by site)
    tr, rest = train_test_split(src, test_size=0.5, stratify=src.site, random_state=rng_seed)
    cal, held = train_test_split(rest, test_size=0.4, random_state=rng_seed)
    model = BrainAgeModel().fit(tr[F].values, tr.age.values).fit_embedding(tr[F].values)

    cal_pred = model.predict_log(cal[F].values)
    cal_scores = np.abs(np.log(cal.age.values) - cal_pred)
    q_src = conformal_quantile(cal_scores, ALPHA)

    rows, extra_rows = [], []
    tgt_pred = model.predict_log(tgt_ctl[F].values)
    held_pred = model.predict_log(held[F].values)

    # 1. Familiar sites (in-distribution reference)
    _record(rows, target, rep, "familiar sites", 0, held.age.values, held.sex.values,
            *_interval(held_pred, q_src))

    # 2. Age-matched familiar-site reference: for each target control, the
    #    held-in source scan closest in age. Separates "new ages" from "new scanner".
    idx = np.abs(held.age.values[None, :] - tgt_ctl.age.values[:, None]).argmin(1)
    _record(rows, target, rep, "familiar sites, age-matched", 0, held.age.values[idx],
            held.sex.values[idx], *_interval(held_pred[idx], q_src))

    # 3. No fix at the new site
    _record(rows, target, rep, "no fix", 0, tgt_ctl.age.values, tgt_ctl.sex.values,
            *_interval(tgt_pred, q_src))

    # 4. Weighted conformal using only unlabeled target scans (controls AND autism).
    #    Swept over regularisation strength C: small C = mild reweighting.
    E = model.embed
    q_w = {}
    for C in WEIGHT_C:
        w_cal, w_tgt = domain_weights(E(src[F].values), E(tgt_all[F].values),
                                      [E(cal[F].values), E(tgt_ctl[F].values)], C=C)
        q_w[C] = weighted_quantile(cal_scores, w_cal, w_tgt, ALPHA)
        _record(rows, target, rep, f"reweighted C={C:g}", 0, tgt_ctl.age.values,
                tgt_ctl.sex.values, *_interval(tgt_pred, q_w[C]),
                extra=dict(ess=effective_sample_size(w_cal)))

    # 5. Few-shot fixes with k healthy local controls
    rng = np.random.default_rng(rng_seed)
    resid_tgt = np.log(tgt_ctl.age.values) - tgt_pred
    for k in K_LOCAL:
        if len(tgt_ctl) - k < MIN_TEST_AFTER_K:
            continue
        perm = rng.permutation(len(tgt_ctl))
        loc, test = perm[:k], perm[k:]
        a, s = tgt_ctl.age.values[test], tgt_ctl.sex.values[test]
        # 5a. local-only recalibration
        q_loc = conformal_quantile(np.abs(resid_tgt[loc]), ALPHA)
        _record(rows, target, rep, "local recalibration", k, a, s, *_interval(tgt_pred[test], q_loc))
        # 5b. normative-style: shift by the local mean offset, keep source width
        b = resid_tgt[loc].mean()
        _record(rows, target, rep, "local shift", k, a, s, *_interval(tgt_pred[test] + b, q_src))
        # 5c. hybrid: local shift + width from reweighted source scores
        _record(rows, target, rep, "hybrid (shift + reweighted)", k, a, s,
                *_interval(tgt_pred[test] + b, q_w[HYBRID_C][test]))

    # 6. Patient stress test: recalibrate the site offset on k healthy controls
    #    versus k autism scans, and see what happens to the patients' brain age gap.
    k = 10
    if len(tgt_ctl) - k >= MIN_TEST_AFTER_K and len(tgt_pat) >= k + MIN_TEST_AFTER_K:
        pat_pred = model.predict_log(tgt_pat[F].values)
        resid_pat = np.log(tgt_pat.age.values) - pat_pred
        pc, pp = rng.permutation(len(tgt_ctl)), rng.permutation(len(tgt_pat))
        for source_kind, b in [("healthy controls", resid_tgt[pc[:k]].mean()),
                               ("patients", resid_pat[pp[:k]].mean())]:
            # Test sets exclude whichever scans were used for recalibration
            ctl_test = pc[k:] if source_kind == "healthy controls" else pc
            pat_test = pp if source_kind == "healthy controls" else pp[k:]
            for grp, pred, ages, ids in [("control", tgt_pred, tgt_ctl.age.values, ctl_test),
                                         ("autism", pat_pred, tgt_pat.age.values, pat_test)]:
                p_log = pred[ids] + b
                lo, hi = _interval(p_log, q_src)
                for pl, ag, l, h in zip(p_log, ages[ids], lo, hi):
                    extra_rows.append(dict(site=target, rep=rep, recalibrated_on=source_kind,
                                           group=grp, age=ag, gap_years=np.exp(pl) - ag,
                                           outside=bool(ag < l or ag > h)))
    return rows, extra_rows


def run_all(df, reps=20, seed=0):
    counts = df[df.control].site.value_counts()
    targets = sorted(counts[counts >= MIN_TARGET_CONTROLS].index)
    rows, extra = [], []
    for t in targets:
        for r in range(reps):
            a, b = run_site(df, t, r, seed + 1000 * r + zlib.crc32(t.encode()) % 997)
            rows += a
            extra += b
    return pd.DataFrame(rows), pd.DataFrame(extra)
