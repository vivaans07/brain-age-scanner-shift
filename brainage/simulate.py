"""Simulated hospitals where the truth is known, to check the guarantees exactly.

Real ABIDE sites have 15 to 100 healthy scans, so the coverage measured at one
site is itself noisy. Here every hospital has a known offset and a known noise
distribution, so the coverage a method delivers at that hospital (its
"conditional coverage") can be computed exactly instead of estimated.

Noise is resampled from real out-of-site residuals, so its shape (heavy tails,
skew) is the real one. Scenarios then break one assumption at a time.
"""
import numpy as np
import pandas as pd

from .deep import _cond_cov, local_only_pac_rank, offset_aware_threshold, split_threshold

ALPHA, DELTA = 0.10, 0.10


def make_scenarios(e):
    """Each scenario returns a function drawing n noise values for one hospital.
    The last one is handled per hospital in run() (a scale drawn per hospital)."""
    e = np.asarray(e) - np.mean(e)
    return {
        "same noise as training sites": lambda n, rng: rng.choice(e, n),
        "noise 30% wider at the new hospital": lambda n, rng: 1.3 * rng.choice(e, n),
        "noise skewed at the new hospital": lambda n, rng: _skew(rng.choice(e, n)),
        "noise width varies like real ABIDE sites": None,
    }


def _skew(x):
    # stretch the lower tail only: some scans predicted much too old
    return np.where(x < 0, 1.6 * x, 0.8 * x) - np.mean(np.where(x < 0, 1.6 * x, 0.8 * x))


def exact_cov(noise_sorted, shift, q):
    """Coverage of |noise - shift| <= q under a hospital's noise distribution,
    from a large sample of that distribution."""
    return _cond_cov(noise_sorted, np.atleast_1d(shift), q)


def run(e, site_scales, ks=(3, 5, 10, 22, 40), n_hosp=2000, n_big=20000, tau=0.14, seed=0):
    """For each scenario and k, simulate n_hosp hospitals. Each has offset
    b ~ N(0, tau^2) (ABIDE's between-site spread) and its own k local scans.
    site_scales: per-site noise SD relative to the pooled SD, measured on ABIDE;
    the last scenario draws each hospital's scale from these."""
    rng = np.random.default_rng(seed)
    e = np.asarray(e) - np.mean(e)
    scen = make_scenarios(e)
    q_plain = split_threshold(e, ALPHA)
    rows = []
    for name, draw in scen.items():
        for k in ks:
            q_avg = offset_aware_threshold(e, e, k, ALPHA, rng=rng)
            q_pac = offset_aware_threshold(e, e, k, ALPHA, delta=DELTA, rng=rng)
            rank = local_only_pac_rank(k, ALPHA, DELTA)
            covs = {m: np.empty(n_hosp) for m in
                    ["shift, source width", "shift, average guarantee", "shift, 90/90 guarantee",
                     "shift, 90/90 + local spread check", "local scans only", "local scans only, 90/90"]}
            for h in range(n_hosp):
                if draw is None:
                    scale = rng.choice(site_scales)
                    d = lambda n, r: scale * r.choice(e, n)
                else:
                    d = draw
                big = np.sort(d(n_big, rng))
                loc = d(k, rng)                 # offset b cancels: work relative to b
                ebar = loc.mean()
                covs["shift, source width"][h] = exact_cov(big, ebar, q_plain)[0]
                covs["shift, average guarantee"][h] = exact_cov(big, ebar, q_avg)[0]
                covs["shift, 90/90 guarantee"][h] = exact_cov(big, ebar, q_pac)[0]
                # spread check: if the local scans are more spread out than training
                # scans, widen by the ratio (never narrow); needs k >= 5
                if k >= 5:
                    ratio = max(1.0, loc.std(ddof=1) / e.std())
                else:
                    ratio = 1.0
                covs["shift, 90/90 + local spread check"][h] = exact_cov(big, ebar, q_pac * ratio)[0]
                # local-only methods see the raw residual b + e, so simulate b explicitly
                b = rng.normal(0, tau)
                s = np.sort(np.abs(loc + b))
                rr = int(np.ceil((k + 1) * (1 - ALPHA)))
                q_loc = s[rr - 1] if rr <= k else np.inf
                q_lp = s[rank - 1] if rank is not None else np.inf
                covs["local scans only"][h] = _two_sided(big + b, q_loc)
                covs["local scans only, 90/90"][h] = _two_sided(big + b, q_lp)
            for m, c in covs.items():
                rows.append(dict(scenario=name, k=k, method=m,
                                 average_coverage=c.mean(),
                                 share_hospitals_below_90=(c < 0.90).mean(),
                                 share_hospitals_below_85=(c < 0.85).mean(),
                                 worst_5pct=np.quantile(c, 0.05)))
    return pd.DataFrame(rows)


def _two_sided(x_sorted_shifted, q):
    if not np.isfinite(q):
        return 1.0
    x = np.sort(x_sorted_shifted)
    return (np.searchsorted(x, q, side="right") - np.searchsorted(x, -q, side="left")) / len(x)
