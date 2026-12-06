"""Conformal interval methods used in the experiments.

All scores are absolute residuals on the log-age scale, so intervals are
multiplicative: a 10-year-old gets a narrower band (in years) than a 40-year-old.
"""
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler


def conformal_quantile(scores, alpha):
    """Split-conformal threshold: the ceil((n+1)(1-alpha))-th smallest score.
    Returns inf when n is too small for the requested level."""
    scores = np.sort(np.asarray(scores))
    n = len(scores)
    k = int(np.ceil((n + 1) * (1 - alpha)))
    return np.inf if k > n else scores[k - 1]


def weighted_quantile(cal_scores, cal_w, test_w, alpha):
    """Weighted conformal threshold (Tibshirani et al. 2019) for each test point.
    The test point's own weight sits at +inf, so a test point that looks
    nothing like the calibration data gets an infinite interval."""
    order = np.argsort(cal_scores)
    s, w = cal_scores[order], cal_w[order]
    cw = np.cumsum(w)
    out = np.empty(len(test_w))
    for i, tw in enumerate(test_w):
        total = cw[-1] + tw
        idx = np.searchsorted(cw / total, 1 - alpha, side="left")
        out[i] = np.inf if idx >= len(s) else s[idx]
    return out


def domain_weights(Z_source, Z_target_unlabeled, Z_eval_list, C=0.1, clip=20.0):
    """Estimate the density ratio p_target(z) / p_source(z) with an L2-regularised
    logistic regression that tells source scans from unlabeled target scans.
    Z is a low-dimensional embedding of each scan (here: 10 principal components
    of the brain features). Smaller C = smoother, more conservative weights.
    Returns clipped weights for each array in Z_eval_list."""
    Z = np.vstack([Z_source, Z_target_unlabeled])
    d = np.r_[np.zeros(len(Z_source)), np.ones(len(Z_target_unlabeled))]
    clf = make_pipeline(StandardScaler(), LogisticRegression(C=C, max_iter=5000)).fit(Z, d)
    prior = len(Z_source) / len(Z_target_unlabeled)
    outs = []
    for Ze in Z_eval_list:
        p = np.clip(clf.predict_proba(Ze)[:, 1], 1e-6, 1 - 1e-6)
        outs.append(np.clip(p / (1 - p) * prior, 0, clip))
    return outs


def effective_sample_size(w):
    w = np.asarray(w)
    return w.sum() ** 2 / (w ** 2).sum()


def wilson_ci(k, n, z=1.96):
    if n == 0:
        return (np.nan, np.nan)
    p = k / n
    den = 1 + z * z / n
    c = (p + z * z / (2 * n)) / den
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return (c - h, c + h)
