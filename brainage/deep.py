"""Second-stage methods: one framework for all three "go deeper" questions.

Residual model on the log-age scale, for a scan with true age a at site s:

    r = log(a) - prediction = g(a) + b_s + e

g(a)  age-dependent bias (brain age models pull old people down and young
      people up: "regression to the mean"). Estimated on source sites.
b_s   site offset: what a new scanner does to the prediction.
e     remaining noise, assumed to have the same distribution at every site.

Intervals are built by test-label inversion: an age a is inside the interval
if its score |log(a) - prediction - g(a) - b_hat| is below a threshold.
Because each candidate age is checked with its own g(a), the bias correction
never peeks at the true age of the person being scored.
"""
import numpy as np
from scipy import stats
from sklearn.model_selection import GroupKFold, KFold

from .model import BrainAgeModel, make_model

BANDS = np.array([0, 12, 18, 30, 200])
BAND_NAMES = ["<12", "12-18", "18-30", "30+"]
AGE_GRID = np.exp(np.linspace(np.log(4), np.log(90), 3000))


def band_of(age):
    return np.digitize(age, BANDS[1:-1])


# ---------------------------------------------------------------------------
# Source-side fitting
# ---------------------------------------------------------------------------
class SourceFit:
    """Everything learned from the source (training) sites.

    Residuals are computed out-of-fold with whole sites held out together
    (GroupKFold), so each source scan is scored by a model that never saw its
    scanner - the same situation as a brand-new hospital. A second set of
    residuals with ordinary random folds gives the naive "no fix" baseline."""

    def __init__(self, src, F, n_folds=5, seed=0, age_bias=True):
        self.F = F
        X, a = src[F].values, src.age.values
        self.model = BrainAgeModel().fit(X, a)
        La = np.log(a)
        oof = np.empty(len(src))
        for tr, te in GroupKFold(n_folds).split(X, groups=src.site.values):
            oof[te] = make_model().fit(X[tr], La[tr]).predict(X[te])
        self.r = La - oof
        oof = np.empty(len(src))
        for tr, te in KFold(n_folds, shuffle=True, random_state=seed).split(X):
            oof[te] = make_model().fit(X[tr], La[tr]).predict(X[te])
        self.r_random = La - oof
        self.src_age, self.src_site = a, src.site.values
        self.L0 = La.mean()
        self.fit_bias(age_bias)

    def fit_bias(self, age_bias=True):
        """Fit r = site effect + g(log age); returns self. Call with False for the
        no-age-correction ablation (use copy.copy first to keep both)."""
        a, r = self.src_age, self.r
        self.age_bias = age_bias
        sites, s_idx = np.unique(self.src_site, return_inverse=True)
        D = np.eye(len(sites))[s_idx]
        B = self._basis(np.log(a)) if age_bias else np.zeros((len(a), 0))
        coef = np.linalg.lstsq(np.c_[D, B], r, rcond=None)[0]
        self.site_eff = dict(zip(sites, coef[:len(sites)]))
        self.beta = coef[len(sites):]
        # g is defined up to a constant; anchor it so its mean over source scans is 0
        self.g0 = (B @ self.beta).mean() if age_bias else 0.0
        self.r_minus_g = r - self.g(a)                 # site offset + noise
        self.e = self.r_minus_g - D @ coef[:len(sites)]
        self.e = self.e - self.e.mean()
        self.e_band = band_of(a)
        # f(a) = log a - g(a); the interval is f^-1 of a band around the prediction
        self._f = np.log(AGE_GRID) - self.g(AGE_GRID)
        self._f_monotone = bool(np.all(np.diff(self._f) > 0))
        return self

    def _basis(self, L):
        x = L - self.L0
        return np.c_[x, x ** 2]

    def g(self, age):
        if not self.age_bias:
            return np.zeros_like(np.asarray(age, dtype=float))
        # Hold g flat outside the source age range: a quadratic fitted mostly on
        # children would otherwise bend sharply for ages the sources never had.
        age = np.clip(np.asarray(age, dtype=float), self.src_age.min(), self.src_age.max())
        return self._basis(np.log(age)) @ self.beta - self.g0

    def predict_log(self, X):
        return self.model.predict_log(X)


# ---------------------------------------------------------------------------
# Thresholds
# ---------------------------------------------------------------------------
def split_threshold(scores, alpha):
    s = np.sort(np.abs(scores))
    k = int(np.ceil((len(s) + 1) * (1 - alpha)))
    return np.inf if k > len(s) else s[k - 1]


def _cond_cov(pool_sorted, ebar, q):
    """Coverage P(|e0 - ebar| <= q) under the empirical distribution of e0."""
    n = len(pool_sorted)
    hi = np.searchsorted(pool_sorted, ebar + q, side="right")
    lo = np.searchsorted(pool_sorted, ebar - q, side="left")
    return (hi - lo) / n


def offset_aware_threshold(e_pool, e_target_pool, k, alpha, delta=None, n_draws=4000, rng=None):
    """Threshold q for |e0 - ebar_k| where ebar_k is the mean of k noise draws:
    the error you make estimating the site offset from k local scans.

    delta=None: marginal (average over hospitals) coverage 1 - alpha.
    delta given: PAC guarantee - with probability 1 - delta over which k
    local scans you happened to get, coverage is at least 1 - alpha.
    e_pool: noise for the local scans; e_target_pool: noise for the person scored
    (e.g. only one age band)."""
    rng = rng or np.random.default_rng(0)
    pool_t = np.sort(e_target_pool)
    if k == 0:
        ebar = np.zeros(n_draws)
    else:
        ebar = rng.choice(e_pool, size=(n_draws, k), replace=True).mean(1)
    if delta is None:
        e0 = rng.choice(e_target_pool, size=n_draws, replace=True)
        return np.quantile(np.abs(e0 - ebar), 1 - alpha, method="higher")
    lo, hi = 0.0, 5.0
    for _ in range(40):
        q = (lo + hi) / 2
        cov = _cond_cov(pool_t, ebar, q)
        if np.quantile(cov, delta) >= 1 - alpha:
            hi = q
        else:
            lo = q
    return hi


def local_only_pac_rank(k, alpha, delta):
    """Smallest order statistic r of k local scores whose coverage is at
    least 1 - alpha with probability 1 - delta (Vovk 2012): coverage of the
    r-th smallest score is Beta(r, k + 1 - r). Returns None if k is too small."""
    for r in range(1, k + 1):
        if stats.beta.cdf(1 - alpha, r, k + 1 - r) <= delta:
            return r
    return None


def min_local_scans_pac(alpha, delta):
    k = 1
    while local_only_pac_rank(k, alpha, delta) is None:
        k += 1
    return k


# ---------------------------------------------------------------------------
# Intervals by test-label inversion
# ---------------------------------------------------------------------------
def invert(pred_log, fit, b_hat, q_by_band):
    """For each scan, the set of ages a with |log a - pred - g(a) - b_hat| <= q(band(a)).
    Returns the (lo, hi) hull of that set (nan if empty, inf if the threshold is infinite)."""
    pred_log = np.asarray(pred_log, dtype=float)
    q_by_band = np.broadcast_to(np.asarray(q_by_band, dtype=float), (4,))
    if np.isinf(q_by_band).any():
        return np.zeros(len(pred_log)), np.full(len(pred_log), np.inf)
    c = pred_log + b_hat
    if fit._f_monotone and np.all(q_by_band == q_by_band[0]):
        q = q_by_band[0]
        lo = np.interp(c - q, fit._f, AGE_GRID, left=AGE_GRID[0], right=np.nan)
        hi = np.interp(c + q, fit._f, AGE_GRID, left=np.nan, right=AGE_GRID[-1])
        return lo, hi
    qA = q_by_band[band_of(AGE_GRID)]
    ok = np.abs(fit._f[None, :] - c[:, None]) <= qA[None, :]
    any_ = ok.any(1)
    lo = np.where(any_, AGE_GRID[ok.argmax(1)], np.nan)
    hi = np.where(any_, AGE_GRID[len(AGE_GRID) - 1 - ok[:, ::-1].argmax(1)], np.nan)
    return lo, hi


def covered(age, pred_log, fit, b_hat, q_by_band):
    q = np.asarray(q_by_band, dtype=float)[band_of(age)]
    return np.abs(np.log(age) - pred_log - fit.g(age) - b_hat) <= q
