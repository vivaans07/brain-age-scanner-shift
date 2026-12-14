# Does ComBat harmonization do the job instead?

ComBat (Johnson et al., 2007; Fortin et al., 2018) is the standard way to remove scanner effects from imaging features in neuroimaging. It estimates a shift and a scale for every feature at every site and maps each site onto a shared reference. The obvious question for this project: if a hospital harmonizes its features with ComBat, are the 90% intervals valid again, and is that better than the output shift used so far?

Code: `brainage/harmonize.py` (ComBat with empirical Bayes, plus harmonizing a new site from a few scans), `run_combat` in `brainage/deep_experiments.py`, `scripts/run_combat.py`, `scripts/summarize_combat.py`, and a unit test with a known site shift in `tests/test_core.py`. Results: `results/combat/summary.md`, `results/combat/fig_combat.png`.

![ComBat vs output shift](../results/combat/fig_combat.png)

## Setup

Same as the rest of the project: leave one ABIDE site out (17 sites), train on healthy controls from the others, and give the held-out site 10 local healthy scans with known ages. 200 random draws of those 10 scans per site.

- **Training.** ComBat is fit on the training sites, with a quadratic in log age so that real age differences between sites are kept. The ridge model is trained on harmonized features.
- **New site.** The 10 local scans estimate the site's shift and scale for each of the 220 features, shrunk across features with empirical Bayes. All other scans at the site are harmonized with those estimates and then predicted.
- **Calibration.** The interval width comes from site-grouped cross-validation in which every held-out training site is harmonized from 10 of its own scans, exactly as a new site would be. So the width already includes the error from estimating ComBat on only 10 scans.
- **Variants.**
  - *Location*: shift only. It needs no age for the scan being harmonized.
  - *Location + scale*: also rescales. That needs an age for each scan, because age effects are removed before rescaling. Using the person's true age would leak the answer, so the usable version plugs in the location-only prediction. The true-age version is shown only as a reference.
  - *No age term*: ComBat without an age covariate, a common shortcut.
- **Compared with** the output shift: add the mean error of the 10 local scans to every prediction, with the average or the 90/90 width from the second stage.

## What it found

| method | coverage | worst site | width | error | offset left at the site |
|---|---|---|---|---|---|
| no fix | 84.7% | 59% | 11.3 yrs | 3.4 yrs | 12.9% of age |
| output shift, average | 90.1% | 71% | 10.2 | 2.8 | 0.6% |
| output shift, 90/90 | 92.2% | 73% | 11.2 | 2.8 | 0.6% |
| ComBat, no age term | 84.5% | 11% | 17.9 | 5.3 | 30.1% |
| ComBat, location | 90.1% | 70% | 11.5 | 3.3 | 7.2% |
| ComBat, location + scale | 89.9% | 72% | 11.6 | 3.3 | 6.9% |
| **ComBat, location + output shift** | **91.6%** | **75%** | **10.9** | **2.9** | **0.6%** |
| ComBat, location + scale, true age (not usable) | 89.6% | 71% | 12.1 | 3.4 | 7.3% |

(Numbers moved by a tenth or two from the first version of this page because adding a method changed the random draws.)

1. **With an age term, ComBat restores average coverage, but no better than the output shift, and less accurately.** Both reach 90% on average from the same 10 scans. The output shift leaves almost no offset (0.6% of age) and cuts the error to 2.8 years; ComBat leaves 7% and 3.3 years. ComBat aligns each feature's average, but the model's error at a site depends on how all 220 features combine, and per-feature corrections estimated from 10 scans do not add up to removing that combined offset. The output shift corrects the one number that matters directly.
2. **Without an age term, ComBat breaks.** At SBL, an adult site (median age 36, against 15 for the training pool), it treats the site's older brains as a scanner effect and removes them: coverage falls to 11% there, and the average error across sites rises to 5.3 years. A site with an unusual age mix and only 10 scans cannot separate scanner from age unless age is in the model. This is a known pitfall, and here it is measured as a coverage failure.
3. **Rescaling adds nothing.** Location + scale is no better than location alone, and giving it the true age does not help either, so the plug-in age loses nothing. With 10 scans the per-feature scales are too noisy to be worth estimating.
4. **No method fixes adults over 30** (about 50% coverage for all of them). That gap comes from the model's pull toward the mean age, which neither harmonization nor a shift addresses. The age-corrected inversion from the second stage is still needed for it.
5. **Sites disagree on which is better,** so the next test ran both: harmonize with ComBat, then shift the output by whatever error the harmonized model still makes on the same 10 scans.

## Doing both: ComBat, then the output shift

The combination is the best usable method in the table.

- **Coverage and width.** 91.6% on average with the worst site at 75%, at a median width of 10.9 years. That is narrower than the output shift with the 90/90 margin (11.2 years, worst site 73%) and better at the worst site, though its guarantee is the average kind, not 90/90.
- **It fixes ComBat's failures.** At SBL, the adult site, ComBat alone reaches 69% to 80%; with the shift on top it reaches 100%. The shift removes the 7% offset ComBat leaves behind.
- **It keeps most of ComBat's wins.** At CALTECH it reaches 80% (shift alone 75%, ComBat alone 74%). At MAX_MUN it reaches 75%, between ComBat alone (80%) and the shift alone (73%).
- **It loses at UCLA_1** (84% against 93% for the 90/90 shift), where the 10 scans have to pay for two estimates instead of one.
- **Adults over 30: 65% coverage**, against 57% for the 90/90 shift and 51% for ComBat alone. This is the largest change, but it rests on about 22 adult test scans per draw spread over six sites, most of the gain comes from two of them (PITT and CALTECH), and it is still far below 90%. The age-corrected inversion from the second stage (86%) remains the fix for adults.

Why it helps: ComBat removes the part of the site difference that shows up feature by feature, so the model sees inputs closer to what it was trained on and pulls less toward the mean age at the site. The shift then removes the offset that ComBat cannot see because it is spread across many features at once.

## What this means for a hospital

If a site already harmonizes with ComBat, include age in the model, and still check coverage on local healthy scans: harmonization does not remove the model's offset. If it does not, the output shift alone is simpler and needs no change to the trained model. Where a site can afford both, harmonizing and then shifting gave the best worst-site coverage of any usable method here.

## Limits

- ComBat here works on FreeSurfer summaries. Image-level harmonization (intensity normalization or learned style transfer) may behave differently, and would need the raw scans and a GPU.
- 10 local scans is small for 220 feature estimates; empirical Bayes helps but cannot fix that. More scans would favor ComBat more than the shift.
- ABIDE sites differ in population as well as scanner, so part of what ComBat removes may be real.

## Run it

```
python scripts/run_combat.py 200
python scripts/summarize_combat.py
```

About a minute on one CPU.
