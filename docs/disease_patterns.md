# Patient calibration when disease changes the brain, not the number

The second stage simulated disease by adding years to the model's output. Real disease
changes the brain itself, and the model only sees what its features let it see. This
check applies disease to the FreeSurfer measurements and lets the model react.

## Two disease patterns

- **Faster aging.** Every measurement moves the way it does over d years of healthy
  development, using slopes learned from the healthy training scans (within site).
- **Alzheimer's-like atrophy.** Hippocampus, amygdala, entorhinal, parahippocampal,
  temporal, fusiform, precuneus, posterior cingulate and inferior parietal regions lose
  a fraction of their volume, thickness and area; ventricles and CSF grow by three times
  that fraction. This is the textbook regional pattern, not a fitted one.

## What the model sees

| Disease | Years the model sees |
|---|---|
| 8 years of faster aging | 5.3 |
| 5 years of faster aging | 3.4 |
| 20% Alzheimer's-like regional loss | 1.3 |
| 10% Alzheimer's-like regional loss | 0.7 |

- The model sees about two thirds of an aging-like change. The rest is lost to its
  pull toward the average training age.
- It is nearly blind to Alzheimer's-like atrophy: a severe regional loss reads as about
  a year. A model trained on 6 to 56-year-olds (mostly children) learned that cortex
  thins and ventricles grow with age, but the hippocampus and temporal lobe carry little
  weight. This is a warning about using a young-cohort brain age model as a dementia
  marker, and it is why the patient arm needs ADNI or OASIS-3 to mean anything.

## What happens to patient calibration

Coverage on healthy controls when the offset is learned from patients only:

| Share of patients sick | Faster aging, 8 yrs (upper quartile) | Atrophy, 20% (upper quartile) | 10 healthy scans |
|---|---|---|---|
| 0% | 89.7% | 89.7% | 89.2% |
| 40% | 89.0% | 89.6% | 89.4% |
| 60% | 85.2% | 89.4% | 89.5% |
| 80% | 75.7% | 89.0% | 89.5% |

## A rule that ties it together

Across all three disease types (output shift, faster aging, atrophy), every severity
and every share sick, the extra error in the patient-based offset follows one line:

**extra offset error (% of age) = 5.1 x (share of patients sick x years the model sees)**,
correlation 0.998.

What this means in practice:

- A hospital can bound the damage before calibrating: if a tenth of its patients have a
  disease that shows up as 3 years on the model, the offset is off by about 1.5% of age,
  which costs well under a point of coverage.
- **Patient calibration fails only for diseases brain age can detect.** A disease the
  model cannot see does not contaminate the offset, but then the model is no use for
  flagging it. A disease it sees strongly contaminates the offset in proportion to how
  common it is.

## Limits

- Both patterns are simulated on a young cohort. The atrophy pattern is textbook, not
  learned from patients, and real atrophy co-occurs with older age, which ABIDE lacks.
- The rule's slope (5.1) depends on the age mix: one year is a bigger share of a
  10-year-old's age than of a 40-year-old's.

Reproduce: `python scripts/run_disease_patterns.py` (about 3 minutes). Tables in
`results/disease/summary.md`.
