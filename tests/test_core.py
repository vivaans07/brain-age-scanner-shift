"""Fast checks of the statistical building blocks (run: python -m pytest -q)."""
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from brainage.conformal import conformal_quantile, weighted_quantile  # noqa: E402
from brainage.deep import (_cond_cov, local_only_pac_rank, min_local_scans_pac,  # noqa: E402
                           offset_aware_threshold, split_threshold)
from brainage.deep_experiments import offset_mixture_em  # noqa: E402


def test_split_conformal_covers_on_average():
    rng = np.random.default_rng(0)
    covs = []
    for _ in range(2000):
        cal, test = rng.standard_t(4, 30), rng.standard_t(4)
        covs.append(abs(test) <= split_threshold(cal, 0.1))
    assert np.mean(covs) >= 0.89


def test_too_few_calibration_scores_give_infinite_interval():
    assert np.isinf(split_threshold(np.ones(8), 0.1))
    assert np.isfinite(split_threshold(np.ones(9), 0.1))


def test_local_only_needs_22_scans_for_90_90():
    assert min_local_scans_pac(0.1, 0.1) == 22
    assert local_only_pac_rank(21, 0.1, 0.1) is None
    assert local_only_pac_rank(22, 0.1, 0.1) == 22


def test_local_only_90_90_holds_exactly():
    # coverage of the r-th order statistic of k uniforms is Beta(r, k+1-r)
    rng = np.random.default_rng(1)
    k = 40
    r = local_only_pac_rank(k, 0.1, 0.1)
    cov = np.sort(rng.random((20000, k)), axis=1)[:, r - 1]
    assert (cov < 0.9).mean() <= 0.11


@pytest.mark.parametrize("k", [3, 10])
def test_offset_aware_90_90_holds_when_noise_matches(k):
    rng = np.random.default_rng(2)
    e = rng.standard_t(5, 5000) * 0.15
    q = offset_aware_threshold(e, e, k, 0.1, delta=0.1, n_draws=20000, rng=rng)
    pool = np.sort(rng.standard_t(5, 200000) * 0.15)
    ebar = (rng.standard_t(5, (4000, k)) * 0.15).mean(1)
    assert (_cond_cov(pool, ebar, q) < 0.9).mean() <= 0.13


def test_offset_aware_average_guarantee():
    rng = np.random.default_rng(3)
    e = rng.normal(0, 1, 5000)
    q = offset_aware_threshold(e, e, 5, 0.1, n_draws=20000, rng=rng)
    pool = np.sort(rng.normal(0, 1, 200000))
    ebar = rng.normal(0, 1, (5000, 5)).mean(1)
    assert abs(_cond_cov(pool, ebar, q).mean() - 0.9) < 0.01


def test_weighted_quantile_with_equal_weights_matches_split():
    rng = np.random.default_rng(4)
    s = np.abs(rng.normal(size=50))
    w = np.ones(50)
    assert np.isclose(weighted_quantile(s, w, np.array([1.0]), 0.1)[0], conformal_quantile(s, 0.1))


def test_two_group_model_recovers_offset_with_strong_disease():
    rng = np.random.default_rng(5)
    b, sig = 0.1, 0.15
    sick = rng.random(400) < 0.4
    r = b + rng.normal(0, sig, 400) - 0.5 * sick
    assert abs(offset_mixture_em(r, sig) - b) < 0.04


DATA = Path(__file__).resolve().parents[1] / "data" / "features.csv"


@pytest.mark.skipif(not DATA.exists(), reason="needs data/features.csv (run_all.sh builds it)")
def test_recipe_runs_every_branch():
    import pandas as pd
    from brainage.features import feature_columns
    from brainage.recipe import calibrate_new_site
    df = pd.read_csv(DATA)
    F = feature_columns(df)
    ctl = df[df.control]
    src, tgt = ctl[ctl.site != "NYU"], ctl[ctl.site == "NYU"]
    pat = df[(df.site == "NYU") & ~df.control]
    for kw in [{}, {"patients": pat}, {"healthy": tgt.iloc[:3]}, {"healthy": tgt.iloc[:8]},
               {"healthy": tgt.iloc[:25]}]:
        cal = calibrate_new_site(src, F, **kw)
        lo, hi = cal.interval(tgt.iloc[30:][F].values)
        assert np.all(lo < hi) and cal.log


def test_combat_removes_known_site_shift():
    """Three sites with known per-feature shifts and scales; a new site
    harmonized from 10 scans should land back near the reference, and the
    age signal should survive."""
    from brainage.harmonize import ComBat
    rng = np.random.default_rng(0)
    p = 40
    beta = rng.normal(0, 0.3, p)

    def site(n, shift, scale, lo, hi):
        age = rng.uniform(lo, hi, n)
        z = 1 + np.outer(np.log(age) - 3, beta) + shift + scale * rng.normal(0, 0.1, (n, p))
        return z, age

    parts = [site(80, 0.0, 1.0, 8, 40), site(80, 0.05, 1.3, 10, 30), site(80, -0.05, 0.8, 15, 50)]
    Z = np.vstack([z for z, _ in parts]); age = np.concatenate([a for _, a in parts])
    sid = np.repeat([0, 1, 2], 80)
    cb = ComBat().fit(Z, age, sid)
    new_shift = rng.normal(0.3, 0.05, p)
    Zn, an = site(60, new_shift, 1.0, 10, 30)
    gd = cb.estimate_site(Zn[:10], an[:10])
    Zh = cb.harmonize(Zn[10:], gd)
    resid_before = np.abs((Zn[10:] - cb._mean(an[10:])).mean(0)).mean()
    resid_after = np.abs((Zh - cb._mean(an[10:])).mean(0)).mean()
    assert resid_after < 0.25 * resid_before
    # age signal kept: harmonized features still track age
    assert np.corrcoef(Zh @ beta, np.log(an[10:]))[0, 1] > 0.9


def test_combat_plus_shift_removes_leftover_offset():
    """After location ComBat, shifting by the k-scan mean error leaves no
    average offset on those scans by construction, and the same shift carries
    to the rest of the site."""
    from brainage.deep_experiments import _combat_predict
    from brainage.harmonize import ComBat
    from sklearn.linear_model import LinearRegression
    rng = np.random.default_rng(1)
    p = 30
    beta = rng.normal(0, 0.3, p)
    age = rng.uniform(8, 40, 300); sid = np.repeat([0, 1, 2], 100)
    Z = np.outer(np.log(age), beta) + rng.normal(0, 0.05, (300, p))
    cb = ComBat().fit(Z, age, sid)
    m = LinearRegression().fit(cb.fit_transform(Z, age, sid), np.log(age))
    an = rng.uniform(10, 30, 60)
    Zn = np.outer(np.log(an), beta) + rng.normal(0, 0.05, (60, p)) + 0.2
    k = 10
    p_shift = _combat_predict(cb, m, Zn[:k], an[:k], Zn[:k], "locshift")
    assert abs(np.mean(np.log(an[:k]) - p_shift)) < 1e-9
    p_rest = _combat_predict(cb, m, Zn[:k], an[:k], Zn[k:], "locshift")
    assert abs(np.mean(np.log(an[k:]) - p_rest)) < 0.1
