# Do brain age intervals stay honest at a new hospital?

Brain age models predict a person's age from an MRI scan. The gap between predicted and real age is used as a marker of brain health. A responsible model should give a range, not a single number: "this brain looks 31 to 42 years old, with 90% confidence." Conformal prediction gives that guarantee, but only if new scans come from the same distribution as the scans used to calibrate it.

Hospitals use different scanners. This project measures how badly a 90% brain age interval breaks when it is moved to a scanner it has never seen, and compares the cheapest ways to repair it.

![Headline figure](results/fig_headline.png)

## Key findings

Leave-one-site-out across 17 ABIDE sites (healthy controls only, 20 random splits per site):

| What | Average coverage | Worst site | Typical width |
|---|---|---|---|
| Familiar scanners (sanity check) | 90.3% | 88.9% | 11.2 years |
| Unseen scanner, no fix | **86.6%** | **61.6%** | 11.6 years |
| Reweight with unlabeled scans from the new site | 87.9% to 91.0% | 64% to 74% | up to 26% of intervals become infinite |
| Shift by the mean error of 5 local healthy scans | 90.4% | 67.4% | 11.2 years |
| Recalibrate on 10 local healthy scans | 89.8% | **85.0%** | 13.1 years |

1. **The guarantee quietly breaks.** At 5 of 17 unseen sites, fewer than 80% of healthy people fall inside a "90%" interval. Nothing in the model's output warns you.
2. **Most of the damage is a scanner offset.** At Yale, OHSU and KKI, coverage was 72%, 71% and 80%. Shifting predictions by the average error of just 5 healthy local scans brought them to 98%, 98% and 94%.
3. **Label-free reweighting is not enough.** Weighted conformal prediction assumes the scanner changes which brains you see, not what a brain's measurements mean. A new scanner changes the measurements themselves, so the assumption fails. Reweighting only raises coverage by making intervals infinite for many scans (see `results/fig_reweighting_tradeoff.png`).
4. **10 local healthy scans are enough to recalibrate.** With 10 healthy controls from the new site, the worst site recovers from 62% to 85%, and to 88% or better with 15 to 20. Normative brain charts usually ask for about 30 site-matched controls. The cost is width: intervals grow from about 11 to 13 years.
5. **Ages over 30 are under-covered everywhere (about 53%),** even on familiar scanners, because ABIDE has few adults over 30. The guarantee is about the average person, and it can fail badly for a minority age group. This is the most important limitation and the next thing to fix.

## Second stage: going deeper

Three follow-up questions, written up in plain language in [docs/second_stage.md](docs/second_stage.md):

- **How many local scans are enough?** With 5 healthy scans, a 90/90 margin and an age check that uses the same scans, average coverage is 94% and the worst of 17 hospitals stays above 83% (no fix: 59%). A formal per-hospital guarantee from local scans alone needs 22.
- **Can a hospital calibrate on its own patients?** Yes, until about 40% of them have the disease: matching the upper quartile of patient errors gets within 1 point of healthy-volunteer coverage. Past half diseased, no label-free method can separate the disease from the scanner.
- **Can intervals be fair across ages?** Over-30 coverage rises from 52% to 86% by correcting the model's pull toward the mean age inside the interval, at the cost of wider adult intervals. Binning by predicted age only reaches 57%.

- **Do the guarantees hold?** On 2,000 simulated hospitals per setting with known truth, the 90/90 margin keeps its promise when noise matches the training sites, but real sites' noise widths vary 0.45x to 1.72x and then a quarter of hospitals fall short. A spread check from the same local scans halves that; only 22-scan local calibration holds in every setting. See [docs/simulation_check.md](docs/simulation_check.md).

- **What if disease changes the brain, not the number?** Applying disease to the measurements shows the model sees two thirds of an aging-like change but only about a year of severe Alzheimer's-like atrophy. Across every disease type, the patient-calibration error follows one line: 5.1% of age per unit of (share sick x years the model sees), r = 0.998. See [docs/disease_patterns.md](docs/disease_patterns.md).

- **A recipe a hospital could run.** `calibrate_new_site` takes whatever local data exists (healthy scans, patients, or nothing), picks the method the evidence supports and logs each decision in plain words. See [docs/new_site_recipe.md](docs/new_site_recipe.md).

- **Would a stronger model fix it?** No. Kernel SVR and gradient boosting fit familiar sites as well as ridge but their error grows about 30% at new sites (ridge: 17%), they shift more and pull harder toward the mean age. Quantile regression (CQR) over-covers the young with intervals 40% wider and still covers adults over 30 less well than the age-corrected inversion. See [docs/model_comparison.md](docs/model_comparison.md).

- **Does ComBat harmonization fix it instead?** With an age term, ComBat from 10 local scans restores average coverage (90%), the same as the output shift, but leaves 7% of the site offset and more error (3.3 vs 2.8 years). Without an age term it erases real age differences: coverage falls to 11% at an adult site. ComBat followed by the output shift is the best usable combination: 91.6% average coverage, 75% at the worst site, 10.9-year intervals. See [docs/combat_harmonization.md](docs/combat_harmonization.md).

![Scan count](results/deep/fig_scan_count.png)

## Why it matters for clinical AI

Models are trained at a few hospitals and deployed at many. A model's uncertainty estimate is only useful if it is still correct at the new hospital. This project shows a simple monitoring and repair recipe: collect a small set of healthy local scans when a model goes live at a new site, check coverage, and recalibrate on those scans rather than on patients.

The patients matter here. Age labels are free at any hospital, but clinic scans come from patients, and their brain age gap is exactly the signal you want to keep. Recalibrating on patients would absorb that signal into the "site correction." In ABIDE the autism group shows almost no brain age gap (about half a year younger than controls), so that stress test is close to null here (`results/summary.md`). A real test needs a cohort with a strong signal, such as Alzheimer's disease (ADNI or OASIS-3).

## Data

[ABIDE I](https://fcon_1000.projects.nitrc.org/indi/abide/), downloaded from the public INDI bucket on AWS: 1,112 people from 20 sites, ages 6 to 64. I used the FreeSurfer 5.1 outputs that ABIDE Preprocessed provides. After removing scans that ABIDE's quality raters marked as failed, 967 scans remain, 514 of them healthy controls. Sites with at least 15 healthy controls (17 of 20) serve as held-out test sites.

ABIDE data is shared under CC BY-NC-SA 3.0 and is not redistributed in this repo. `scripts/download_abide.py` fetches it. No account is needed.

## Method

1. **Features:** 220 numbers per scan from FreeSurfer: cortical thickness, gray matter volume and surface area for 34 regions per hemisphere, subcortical volumes and global volumes.
2. **Brain age model:** ridge regression on log-transformed features, predicting log(age). It is off by 3.0 years on average under random cross-validation and 3.3 years when the test site is unseen (age range 6 to 64).
3. **Intervals:** split conformal prediction on the log-age scale, so the interval is wider in years for older people. The training pool is split 50/30/20 into fitting, calibration and a familiar-site check.
4. **Leave one site out:** for each of 17 sites, train and calibrate on the other 19 sites, then measure coverage on that site's healthy controls. Each experiment is repeated over 20 random splits.
5. **Age-matched check:** for each target scan, the familiar-site scan closest in age. This separates "the new site has unusual ages" from "the new site has a different scanner."
6. **Fixes compared:**
   - **Reweighting (label-free):** a logistic regression tells source scans from unlabeled scans of the new site (patients included), using 10 principal components of the features as the embedding. The odds become weights on the calibration scores (Tibshirani et al., 2019). I swept the regularization strength and report effective sample size.
   - **Local shift:** subtract the mean error on k healthy local scans and keep the source interval width.
   - **Local recalibration:** use k healthy local scans as the whole calibration set. Below 9 scans a 90% conformal interval is infinite by construction.
   - **Hybrid:** local shift plus reweighted width.
7. **Metrics:** coverage at the held-out site (macro-averaged across sites, plus the worst site and a Wilson 95% interval per site), interval width, coverage by age band and sex, effective sample size of the weights, and the patient stress test.

## Repo layout

```
brainage/features.py      FreeSurfer stats -> feature table, QC filtering
brainage/model.py         ridge brain age model and the scan embedding
brainage/conformal.py     split, weighted and local conformal methods; Wilson CIs
brainage/experiment.py    leave-one-site-out experiment and all fixes
brainage/deep.py          second stage: offset + age-bias model, guarantees, interval inversion
brainage/deep_experiments.py  scan-count, patient-calibration and age-fair experiments
pilots/                   exploratory pilots that motivated the second stage
docs/second_stage.md      plain-language write-up of the second stage
brainage/simulate.py      simulated hospitals with known truth, to check the guarantees
docs/simulation_check.md  write-up of that check
brainage/disease.py       disease applied to brain measurements (faster aging, regional atrophy)
docs/disease_patterns.md  write-up of the disease-pattern check
brainage/recipe.py        calibrate_new_site: one call for a new hospital
docs/new_site_recipe.md   write-up and walkthrough on held-out sites
brainage/models.py        kernel SVR, gradient boosting, ensemble, quantile models
scripts/run_models.py     model comparison and CQR over held-out sites
docs/model_comparison.md  write-up: stronger models and quantile regression
brainage/harmonize.py     ComBat harmonization, including a new site from a few scans
scripts/run_combat.py     ComBat vs output shift over held-out sites
docs/combat_harmonization.md  write-up: ComBat harmonization
tests/                    checks of the statistical building blocks (python -m pytest -q)
scripts/                  download, build features, run, summarize
results/summary.md        all tables
results/*.png             figures
results/deep/             second-stage tables and figures
```

Reproduce everything with `pip install -r requirements.txt && ./run_all.sh` (about 10 minutes on a laptop CPU, no GPU).

## Limitations and next steps

- **Features, not images.** The model uses FreeSurfer summaries rather than a 3D CNN on raw scans, so it ran on a CPU. A CNN would lower error, and its embedding is the natural input for reweighting. That is the next step on a GPU.
- **Age-conditional coverage.** Addressed in the second stage; ABIDE has few adults, so OpenBHB is needed to confirm it.
- **Small sites.** Many ABIDE sites have 15 to 30 healthy scans, so per-site coverage is noisy. OpenBHB (71 sites, 5,330 controls) would give tighter estimates.
- **Site equals scanner plus protocol plus population.** ABIDE sites differ in more than hardware. The age-matched check separates age effects, but not every other difference.
- **Patient arm.** The autism comparison is close to null; Alzheimer's data (ADNI, OASIS-3) is needed for a real disease test.

## Related work

- Ernsting et al., 2023: conformal brain age intervals, calibration assumed to match test data. [arXiv:2302.05304](https://arxiv.org/abs/2302.05304)
- Lambert et al., MICCAI 2024: weighted conformal with latent-feature density ratios, applied to brain tumor volume.
- Tibshirani, Barber, Candès and Ramdas, 2019: conformal prediction under covariate shift.
- Fortin et al., 2018: ComBat harmonization of cortical thickness across scanners. Johnson, Li and Rabinovic, 2007: the original ComBat.
- Di Martino et al., 2014: the ABIDE dataset.
