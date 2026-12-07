# Do the guarantees actually hold? A check on simulated hospitals

Real ABIDE sites have 15 to 100 healthy scans, so the coverage measured at one site
is itself noisy, and it is hard to tell a method that misses its promise from bad luck.
This check builds simulated hospitals where the truth is known, so the coverage each
method delivers at each hospital can be computed exactly.

## How it works

- Noise is resampled from the model's real out-of-site errors, so it has the real
  shape (heavy tails, slight skew), not a textbook bell curve.
- Each hospital gets a site offset with ABIDE's real spread (14% of age).
- It scans k healthy volunteers; each method builds its interval from them.
- Coverage at that hospital is computed from 20,000 draws of its own noise.
- 2,000 hospitals per setting. A "90/90" method promises that at most 10% of
  hospitals get less than 90% coverage.

Four settings break one assumption at a time: noise the same as at training sites,
30% wider, skewed, and widths that vary across hospitals the way real ABIDE sites do
(0.45x to 1.72x the pooled width).

## What it found

Share of hospitals below 90% coverage (target: at most 10%):

| Method | Same noise | Width varies like ABIDE | 30% wider | Skewed |
|---|---|---|---|---|
| Shift, 90/90 margin, k = 10 | 10.8% | 25.0% | 100% | 100% |
| Shift, 90/90 + spread check, k = 10 | 5.3% | 14.1% | 56.5% | 49.0% |
| Local scans only, 90/90, k = 22 | 8.6% | 10.0% | 9.2% | 10.2% |

- **The 90/90 margin does what it says when its assumption holds** (10 to 11.5% of
  hospitals below 90%, within simulation error of the 10% target).
- **Real sites break that assumption.** Their noise widths range from 0.45x to 1.72x,
  and under that spread the margin leaves a quarter of hospitals short.
- **A cheap spread check helps.** If the k local scans scatter more than the training
  scans did, widen the interval by that ratio (never narrow it). This halves the failures
  and costs about half a year of width on real data. On ABIDE it lifts the worst hospital
  from 84% to 88% with 5 scans.
- **Only local-only calibration is assumption-free.** With 22 scans it holds its promise
  in every setting, as the order-statistic math says it must.

## The practical rule this gives

- Under 22 healthy scans: shift by the local offset, add the 90/90 margin, the age check
  and the spread check. Average coverage 95%, worst real hospital 88% with 5 scans.
- 22 or more: switch to local-only calibration for a guarantee that needs no assumptions.

## Tests

`tests/test_core.py` checks the building blocks on known distributions: split conformal
coverage, the 22-scan bound and its exact Beta coverage, the 90/90 and average margins,
weighted quantiles, and the two-group patient model. Run `python -m pytest -q`.

Reproduce: `python scripts/run_simulation.py` (about 30 seconds). Tables in
`results/simulation/summary.md`.
