# Do stronger models or quantile regression fix the problem?

Two natural objections to this project: "ridge is too simple, a flexible model would not shift so much at new sites", and "conformalized quantile regression (CQR) already gives intervals that adapt to age, so the age-fairness fix is unnecessary". This stage tests both on the same 17 held-out ABIDE sites.

Code: `brainage/models.py`, `run_models` and `run_cqr` in `brainage/deep_experiments.py`, `scripts/run_models.py`, `scripts/summarize_models.py`. Results: `results/models/summary.md`, `results/models/fig_models.png`.

![model comparison](../results/models/fig_models.png)

## Setup

- **Models.** Ridge on log features (the baseline), a kernel SVR, histogram gradient boosting, and the average of ridge and boosting. All predict log age from log1p FreeSurfer features.
- **Familiar vs new site.** "Familiar" error is from ordinary 5-fold cross-validation, where every site is in training. "New site" error is from leaving the whole site out.
- **Pull toward the mean age.** Within each site, the slope of the error on log age. Zero means no pull; one means the model predicts the same age for everyone.
- **Coverage.** Split conformal 90% intervals, calibrated out-of-site, with no fix and with the 10-healthy-scan shift plus the 90/90 margin from the second stage. 100 random draws of the 10 local scans per site.
- **CQR** (Romano et al., 2019). Gradient-boosted 5% and 95% quantile models, calibrated with site-grouped out-of-fold scores, a site offset estimated from a median model and the same 10 local scans, and the same offset-error margin. Compared with the age-corrected inversion from the second stage.

## What it found

| model | error, familiar sites | error, new site | site offset | pull to mean | coverage, no fix (worst site) | coverage, 10-scan fix (worst site) | width |
|---|---|---|---|---|---|---|---|
| ridge | 2.92 yrs | 3.42 yrs | 12.9% | 0.37 | 84.7% (59%) | 92.2% (73%) | 11.2 yrs |
| kernel SVR | 2.96 | 3.94 | 14.7% | 0.49 | 82.6% (20%) | 92.0% (72%) | 12.9 |
| gradient boosting | 3.09 | 3.98 | 15.2% | 0.47 | 83.0% (53%) | 91.6% (72%) | 13.3 |
| ridge + boosting | 2.85 | 3.62 | 13.9% | 0.42 | 84.6% (59%) | 91.9% (72%) | 12.0 |

1. **Flexible models fit familiar sites as well as ridge, but transfer worse.** Their error grows about 30% when the site is new (ridge: 17%), their site offsets are larger and they pull harder toward the mean age. The extra flexibility is spent learning site-specific patterns. The ensemble has the lowest familiar-site error but still loses to ridge at new sites.
2. **The coverage problem is not a ridge artifact.** With no fix every model under-covers, and the kernel SVR's worst site falls to 20%. The 10-scan shift brings all four to about 92% on average, so the fix carries over to any model, but none beats ridge on width.
3. **Models disagree on which sites are shifted** (correlation of site offsets with ridge: 0.89 for the ensemble, 0.64 for boosting, 0.49 for SVR). A site's offset is a property of the model and the site together, so it has to be measured for each model that is deployed. A list of "bad scanners" from one model would not carry over.

| method (both with the 10-scan shift) | overall | width | under 12 | 12-18 | 18-30 | 30+ |
|---|---|---|---|---|---|---|
| CQR, boosting quantiles | 97.9% | 19.3 yrs | 96.1% | 99.8% | 98.5% | 82.2% |
| age-corrected inversion, ridge | 90.5% | 13.8 yrs | 82.7% | 91.0% | 89.9% | 85.4% |

4. **CQR does not solve age fairness here.** It over-covers children and teenagers with intervals 40% wider, and still covers adults over 30 less well than the age-corrected inversion. Quantile models learn the spread of ages given the features, but the under-coverage of adults comes from bias (the pull toward the mean), and the quantile models inherit that bias at a new site. Correcting the bias directly is both narrower and fairer.
5. **The age-corrected inversion has its own weak spot:** under-12 coverage is 83%. ABIDE's youngest children sit at the edge of the training range, where the bias curve is clamped. A larger dataset with more young children (OpenBHB) would show whether this is real or small-sample noise.

## Limits

- No CNN. On images, a deep model could behave differently, though the same test (familiar vs new-site error and offsets) applies directly to its predictions.
- Hyperparameters were set once and not tuned per held-out site, which is how they would be fixed before deployment. Tuning might narrow the gap between models, but the familiar-to-new-site gap is the point.
- 100 draws per site of the 10 local scans; per-site coverage is still noisy where sites have 15 to 25 controls.

## Run it

```
OMP_NUM_THREADS=1 python scripts/run_models.py models 100
OMP_NUM_THREADS=1 python scripts/run_models.py cqr 100
python scripts/summarize_models.py
```

Setting `OMP_NUM_THREADS=1` matters: the boosting models stall on machines with many threads. Each run takes about 25 minutes on one CPU.
