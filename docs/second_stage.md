# Second stage: three deeper questions

The first stage showed that 90% brain age intervals lose coverage at a hospital the
model never saw, and that a few healthy local scans fix most of it. This stage asks
three questions a hospital would ask before trusting that fix. All results are
leave-one-site-out on ABIDE I (17 sites with 15+ healthy scans), ridge regression on
FreeSurfer features, 90% target coverage. Numbers and tables: `results/deep/summary.md`.

## The model behind all three

Every new hospital is treated as doing two things to a prediction:

1. **A site offset.** Its scanner and protocol push every prediction up or down by
   roughly the same proportion. Across ABIDE the offset varies by about 14% of age
   from site to site, while the scatter within a site is about 17%.
2. **An age-dependent bias.** Like most brain age models, this one pulls adults down
   and children up toward the average training age ("regression to the mean"). Where a
   hospital's patients span a wide age range (CALTECH, MAX_MUN, USM), that bias looks
   like a scanner problem but is not one, and a single offset cannot fix it.

The source residuals are computed with whole sites held out, so the model learns how
wrong it is at a hospital it has not seen, not at one it has.

The age bias is handled by **inverting** the interval: for each candidate age, ask
whether the scan would be a typical scan for someone of that age at this hospital,
and keep every age for which the answer is yes. This never looks at the person's true
age, so it is a valid interval rather than a corrected point estimate.

## 1. How many healthy local scans are enough?

**Question.** A hospital collects k scans of healthy volunteers to measure its offset.
How large must k be, and can we promise coverage for this particular hospital rather
than on average over hospitals?

**What we did.**
- Estimated the offset as the average residual of the k local scans.
- Widened the interval to account for the error in that average, by simulation from
  the source noise. Two versions: an average guarantee (90% over hospitals) and a
  "90/90" guarantee (90% coverage at this hospital with 90% probability over which
  k volunteers happened to be scanned).
- Compared with recalibrating on local scans alone, whose exact 90/90 bound comes from
  order statistics (Vovk 2012) and needs **22 scans**.
- Added an assumption check that uses the same k scans: if their errors trend with age,
  the offset is not constant, so the method switches to the age-corrected interval.

**What we found (200 random draws of local scans per site).**

| k = 5 scans | Mean coverage | Worst site | Width (yrs) |
|---|---|---|---|
| No fix | 84.7% | 59.4% | 11.2 |
| Shift by local offset | 86.7% | 62.0% | 9.7 |
| Shift + 90/90 margin | 92.8% | 71.6% | 12.3 |
| Shift + 90/90 margin + age check | **94.4%** | **83.6%** | 12.8 |
| Local scans only | needs 9+ scans | | |

- The guarantee itself is cheap: past about 10 scans it adds well under a year of width.
- The margin alone does not rescue the worst sites, because their problem is the age
  bias, not too few scans. The age check does: it switches at CALTECH, MAX_MUN and USM
  in 96 to 100% of draws and at narrow-age sites in under 5%.
- Local-only recalibration is the most robust (worst site 89.8% at k = 10) but needs
  9 scans to work at all and 22 for the 90/90 promise.

**Practical answer.** With 5 healthy scans and the age check, average coverage is 94%
and the worst hospital stays above 83%. Going from 5 to 10 scans buys little; going to
22 buys a formal per-hospital guarantee with no modelling assumptions.

**Assumption to state.** The 90/90 margin assumes the noise left after the offset has
the same shape at every hospital. Where that fails (UM_2), coverage falls to 77 to 80%.

## 2. Calibrating on the hospital's own patient scans

**Question.** Most hospitals have no budget to scan healthy volunteers, but they have
many patient scans with known ages. Can the offset be learned from patients, when some
of them have a disease that changes brain age?

**What we did.** ABIDE's autism scans stand in for a clinic's patient stream (their
brain age gap is near zero). A share of them (0 to 80%) received a simulated disease
that makes the brain look 3, 5 or 8 years older. Four label-free estimators of the
offset were compared with 10 healthy scans:
- mean and median of patient residuals;
- **upper quartile matched**: disease only makes brains look older, so the upper part
  of the patient residuals is mostly healthy; match it to the same quantile of the
  source noise;
- a two-group model (healthy and diseased normal components, shared known spread).

**What we found** (disease adds 5 years).

| Share sick | Healthy scans (offset error) | Upper quartile matched | Mean | Two-group |
|---|---|---|---|---|
| 0% | 3.7% | 6.0% | 5.0% | 9.6% |
| 20% | 3.7% | 5.6% | 5.3% | 9.6% |
| 40% | 3.7% | 7.5% | 9.8% | 11.5% |
| 60% | 3.6% | 12.7% | 15.7% | 14.1% |

- Up to about 40% sick, patient scans work almost as well as healthy volunteers:
  coverage on healthy controls 88.8% to 89.7% versus 89.4%.
- Past half sick, every label-free method absorbs part of the disease into the offset
  and erases the signal it is meant to detect. This is a limit of the data, not of the
  estimator: without labels, a hospital where everyone is 5 years older is
  indistinguishable from a scanner that adds 5 years.
- The two-group model only helps when the disease effect is large (8 years, 60% sick).
- **Group comparisons are immune.** The brain age gap between sick and healthy patients
  at the same hospital is recovered (4.3 to 5 of 5 years) whatever offset is used.
  The offset only matters for flagging individual patients against a norm.
- **A free warning sign.** The size of the offset estimated from patients alone tracks
  how much coverage would be lost with no fix (Spearman rho = -0.64 across 16 sites),
  so a hospital can see that it needs calibration before collecting any healthy scans.

**Limitation.** The disease is simulated as a uniform shift. Real diseases (Alzheimer's,
MS) change some regions more than others. Testing that needs ADNI or OASIS-3, which
require a data use application.

## 3. Age-fair intervals

**Question.** In the first stage, people over 30 were covered only about 52% of the time
even at familiar hospitals. Is that fixable?

**What we did.** Four interval shapes, all with the same 10-scan offset fix:
- one width for everyone (first-stage method);
- width chosen by predicted-age band (the standard "Mondrian" fix);
- the inverted, age-corrected interval with one width;
- the inverted interval with a width learned separately for each true-age band
  (label-conditional, the version that targets coverage within every age band).

**What we found.**

| Method | Overall | Under 12 | 12-18 | 18-30 | 30+ | Width (yrs) |
|---|---|---|---|---|---|---|
| One width | 90.2% | 89.8% | 94.3% | 91.1% | **51.9%** | 10.2 |
| Width by predicted age | 90.3% | 87.0% | 94.3% | 92.0% | 57.1% | 10.2 |
| Age-corrected, one width | 90.8% | 82.5% | 91.0% | 89.7% | **85.9%** | 14.1 |
| Age-corrected, width by true age | 90.6% | 87.9% | 90.3% | 86.6% | 82.7% | 13.3 |

- Binning by predicted age barely helps, because the problem is not that adults are
  noisier: their predictions are pulled toward the mean, so an adult's scan is
  predicted young and lands in the wrong bin. Correcting the bias is what works.
- The cost is width: adult intervals honestly become wide (the model cannot tell a
  35-year-old from a 50-year-old brain well with these features), raising the median
  from 10 to 13 to 14 years.

**Limitation.** ABIDE has only about 21 test scans over 30 per draw, so the 30+ numbers
are rough. OpenBHB (71 sites, ages 6 to 86) is the right test set; downloading it needs
an IEEE DataPort account.

## What is new here

- Coverage at an unseen scanner, the number of local scans needed, and a per-hospital
  (90/90) promise have not been tested together for brain age. Ernsting 2023 assumes
  calibration data match the test hospital; Samanta 2026 reports age-band failure but
  no site analysis and lists age-conditional calibration as future work.
- Calibrating from a hospital's patient stream, with the breakdown point measured
  (about 40 to 50% diseased), is not covered by ComBat-style harmonization papers,
  which assume healthy reference scans and do not report intervals.
- The finding that the worst "scanner" failures are age bias, detectable from the same
  few local scans, ties the scanner-shift and age-fairness problems together.

## Honest limits of the guarantees

- Source residuals are out-of-fold, so the guarantees are approximate, not exact
  finite-sample ones.
- The offset margins rest on one modelling assumption (same noise shape at every
  hospital after the offset); the local-only bound does not.
- The patient method has no formal guarantee; its breakdown point is measured, not proven.
- Features, not images: a 3D CNN on a GPU would change the numbers, not the method.
