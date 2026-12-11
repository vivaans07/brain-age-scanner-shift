"""ComBat harmonization (Johnson, Li and Rabinovic 2007; Fortin et al. 2018)
for a model that is already trained and a new site that sends k scans.

Works on log1p FreeSurfer features. Each feature is modeled as
    z = alpha + age_terms(age) @ beta + sigma * (gamma_site + sqrt(delta_site) * noise)
where age_terms is a quadratic in centered log age. ComBat estimates each
site's location gamma and scale delta, shrinks them across features with
empirical Bayes, and maps the site back onto the pooled reference.

At a new site the k scans (with ages, since they are healthy volunteers)
estimate gamma and delta. Location-only harmonization needs no age for the
scan being harmonized. Location + scale needs one, because the age terms are
removed before rescaling; using the person's true age there would leak the
answer, so `harmonize(..., age=None)` plugs in the location-only prediction.
"""
import numpy as np


def _age_terms(age, c):
    la = np.log(age) - c
    return np.column_stack([la, la ** 2])


def _eb(s, iters=50):
    """Empirical Bayes estimates of gamma, delta per feature for one site.
    s: (n_scans, n_features) standardized data from that site."""
    n = s.shape[0]
    g_hat = s.mean(0)
    d_hat = s.var(0, ddof=1) if n > 1 else np.ones(s.shape[1])
    g_bar, t2 = g_hat.mean(), g_hat.var(ddof=1)
    m, v = d_hat.mean(), d_hat.var(ddof=1)
    a, b = (2 * v + m ** 2) / v, (m * v + m ** 3) / v
    g, d = g_hat.copy(), d_hat.copy()
    for _ in range(iters):
        g_new = (n * t2 * g_hat + d * g_bar) / (n * t2 + d)
        ss = ((s - g_new) ** 2).sum(0)
        d_new = (0.5 * ss + b) / (n / 2 + a - 1)
        done = np.max(np.abs(g_new - g)) < 1e-6 and np.max(np.abs(d_new - d)) < 1e-6
        g, d = g_new, d_new
        if done:
            break
    return g, d


class ComBat:
    """Fit on the training sites; `fit_transform` harmonizes them for training,
    `estimate_site` + `harmonize` handle a new site from a few scans."""

    def __init__(self, use_age=True):
        self.use_age = use_age

    def fit(self, Z, age, site):
        site = np.asarray(site)
        self.c = np.log(age).mean()
        sites = np.unique(site)
        D = np.column_stack([(site == s).astype(float) for s in sites])
        A = _age_terms(age, self.c) if self.use_age else np.zeros((len(age), 0))
        coef, *_ = np.linalg.lstsq(np.column_stack([D, A]), Z, rcond=None)
        w = D.mean(0)                                  # sites weighted by size
        self.alpha = w @ coef[:len(sites)]
        self.beta = coef[len(sites):]
        fitted = D @ coef[:len(sites)] + A @ self.beta
        self.sigma = np.sqrt(((Z - fitted) ** 2).mean(0))
        self.sigma[self.sigma == 0] = 1.0
        self._train = (Z, age, site, sites)
        return self

    def _mean(self, age):
        if not self.use_age:
            return self.alpha
        return self.alpha + _age_terms(age, self.c) @ self.beta

    def _std(self, Z, age):
        return (Z - self._mean(age)) / self.sigma

    def estimate_site(self, Z, age):
        """gamma, delta for a site from its scans (known ages)."""
        return _eb(self._std(Z, age))

    def harmonize(self, Z, gd, scale=False, age=None):
        g, d = gd
        if not scale:
            return Z - self.sigma * g
        if age is None:
            raise ValueError("location + scale needs an age for each scan")
        s = self._std(Z, age)
        return self.sigma * (s - g) / np.sqrt(d) + self._mean(age)

    def fit_transform(self, Z, age, site):
        self.fit(Z, age, site)
        out = np.empty_like(Z)
        for s in self._train[3]:
            i = self._train[2] == s
            out[i] = self.harmonize(Z[i], self.estimate_site(Z[i], age[i]), scale=True, age=age[i])
        return out
