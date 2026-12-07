"""Simulated disease applied to the brain measurements themselves, so the model
has to "see" it through its features, instead of adding years to its output.

Two patterns:
- aging_pattern(d): every measurement moves the way it does over d years of
  normal development/aging (slopes learned from healthy training scans). A
  disease that simply ages the brain.
- atrophy(s): an Alzheimer's-like pattern. Medial temporal and posterior regions
  (hippocampus, amygdala, entorhinal, parahippocampal, temporal, fusiform,
  precuneus, posterior cingulate, inferior parietal) lose a fraction s of volume,
  thickness and area; ventricles and CSF grow by 3s. Real atrophy is regional,
  and a model trained mostly on children may read it very differently from aging.
"""
import numpy as np

AD_REGIONS = ["hippocampus", "amygdala", "entorhinal", "parahippocampal", "inferiortemporal",
              "middletemporal", "superiortemporal", "temporalpole", "fusiform", "precuneus",
              "posteriorcingulate", "inferiorparietal"]
FLUID = ["lateral-ventricle", "inf-lat-vent", "3rd-ventricle", "csf"]


def age_slopes(src, F):
    """Per-feature slope of log(1 + feature) on log(age), within site."""
    L = np.log(src.age.values)
    Y = np.log1p(np.clip(src[F].values, 0, None))
    # remove site means so the slope is the within-site (biological) one
    for s in np.unique(src.site.values):
        m = src.site.values == s
        Y[m] -= Y[m].mean(0)
        L = L.copy()
        L[m] -= L[m].mean()
    return (L @ Y) / (L @ L)


def aging_pattern(X, F, ages, slopes, d):
    """Measurements as they would look d years later along the healthy trajectory."""
    dl = np.log(ages + d) - np.log(ages)
    return np.expm1(np.log1p(np.clip(X, 0, None)) + slopes[None, :] * dl[:, None])


def atrophy(X, F, s):
    X = X.copy()
    f = [c.lower() for c in F]
    shrink = np.array([any(r in c for r in AD_REGIONS) for c in f])
    grow = np.array([any(r in c for r in FLUID) for c in f])
    X[:, shrink] *= (1 - s)
    X[:, grow] *= (1 + 3 * s)
    return X
