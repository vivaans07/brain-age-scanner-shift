"""One entry point a new hospital could call: give it whatever local data you
have, get calibrated 90% brain age intervals and a plain record of what was
decided and why. The choices follow the experiments in docs/:

  22+ healthy local scans  -> local-only calibration with the 90/90 order-statistic
                              bound (no modelling assumptions)
  5-21 healthy scans       -> shift by the local offset + 90/90 margin, with an age
                              check (switch to the age-corrected interval if errors
                              trend with age) and a spread check (widen if local
                              scans scatter more than training scans)
  1-4 healthy scans        -> shift + 90/90 margin (too few scans to check anything)
  patients with ages only  -> offset from the upper quartile of patient errors, with
                              the expected bias from share sick x visible effect
  nothing                  -> source width that already includes between-site spread
"""
import copy
from dataclasses import dataclass, field

import numpy as np
from scipy import stats

from .deep import (SourceFit, invert, local_only_pac_rank, min_local_scans_pac,
                   offset_aware_threshold, split_threshold)

ALPHA, DELTA = 0.10, 0.10
BIAS_PER_SICK_YEAR = 0.051      # docs/disease_patterns.md: offset bias per (share sick x years seen)


@dataclass
class SiteCalibration:
    fit: SourceFit
    b: float
    q: float
    log: list = field(default_factory=list)

    def interval(self, X):
        """90% interval in years for each scan (rows of X, same features as training)."""
        p = self.fit.predict_log(X)
        return invert(p, self.fit, self.b, self.q)


def calibrate_new_site(src, F, healthy=None, patients=None, expected_share_sick=None,
                       expected_years_seen=None, assumption_free=True, alpha=ALPHA, delta=DELTA, seed=0):
    """src: healthy training scans (DataFrame with features F, age, site).
    healthy: local healthy scans with age (optional). patients: local patient
    scans with age (optional). Returns a SiteCalibration."""
    rng = np.random.default_rng(seed)
    fit = SourceFit(src, F, seed=seed)                    # age-corrected version
    fit0 = copy.copy(fit).fit_bias(False)                 # plain version
    n_need = min_local_scans_pac(alpha, delta)
    k = 0 if healthy is None else len(healthy)
    log = []

    if k >= n_need and assumption_free:
        r = np.log(healthy.age.values) - fit0.predict_log(healthy[F].values)
        rank = local_only_pac_rank(k, alpha, delta)
        q = np.sort(np.abs(r))[rank - 1]
        log.append(f"{k} healthy local scans (>= {n_need}): local-only calibration, "
                   f"90% coverage with 90% confidence, no assumptions about other sites. "
                   f"It can be wide where the site offset is large; pass assumption_free=False "
                   f"for the narrower shift method.")
        return SiteCalibration(fit0, 0.0, q, log)

    if k >= 1:
        a = healthy.age.values
        p = fit0.predict_log(healthy[F].values)
        r_raw = np.log(a) - p
        use_age = False
        if k >= 5:
            pval = stats.pearsonr(np.log(a), r_raw)[1]
            use_age = pval < 0.10
            log.append(f"Age check: local errors {'do' if use_age else 'do not'} trend with age "
                       f"(p = {pval:.2f}); using the {'age-corrected' if use_age else 'plain'} interval.")
        f = fit if use_age else fit0
        r = np.log(a) - p - f.g(a)
        q = offset_aware_threshold(f.e, f.e, k, alpha, delta=delta, rng=rng)
        if k >= 5:
            ratio = max(1.0, r.std(ddof=1) / f.e.std())
            q *= ratio
            log.append(f"Spread check: local scatter is {r.std(ddof=1) / f.e.std():.2f}x training; "
                       f"widened by {ratio:.2f}x.")
        log.insert(0, f"{k} healthy local scans: site offset {100 * (np.exp(r.mean()) - 1):+.1f}% of age"
                      f"{' (after age correction)' if use_age else ''}, 90/90 margin for the error "
                      f"in that estimate.")
        return SiteCalibration(f, r.mean(), q, log)

    if patients is not None and len(patients) >= 10:
        r = np.log(patients.age.values) - fit0.predict_log(patients[F].values)
        b = np.quantile(r, 0.75) - np.quantile(fit0.e, 0.75)
        q = offset_aware_threshold(fit0.e, fit0.e, 10, alpha, rng=rng)
        log.append(f"No healthy scans; offset {100 * (np.exp(b) - 1):+.1f}% of age estimated from the "
                   f"upper quartile of {len(patients)} patient scans. No formal guarantee.")
        if expected_share_sick is not None and expected_years_seen is not None:
            bias = BIAS_PER_SICK_YEAR * expected_share_sick * expected_years_seen
            log.append(f"Expected extra offset error from disease: about {100 * bias:.1f}% of age "
                       f"({expected_share_sick:.0%} sick x {expected_years_seen:g} years seen).")
        if abs(b) > 0.10:
            log.append("Warning: the offset is large; coverage without this fix would likely be poor.")
        return SiteCalibration(fit0, b, q, log)

    b0 = fit0.r_minus_g.mean()
    q = split_threshold(fit0.r_minus_g - b0, alpha)
    log.append("No local data: using a width that already includes the spread between sites. "
               "Average coverage holds over hospitals, not at this one.")
    return SiteCalibration(fit0, b0, q, log)
