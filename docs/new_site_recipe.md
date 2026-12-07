# A recipe a new hospital could run

`brainage/recipe.py` turns the experiments into one call:

```python
from brainage.recipe import calibrate_new_site
cal = calibrate_new_site(training_scans, features, healthy=local_healthy, patients=local_patients)
lo, hi = cal.interval(new_scans[features].values)   # 90% brain age intervals, in years
print("\n".join(cal.log))                             # what was decided and why
```

Give it whatever local data the hospital has. It picks the method the experiments
support for that amount of data and writes down each decision in plain words.

| Local data | What it does | Evidence |
|---|---|---|
| 22+ healthy scans | Local-only calibration: 90% coverage with 90% confidence, no assumptions | Exact order-statistic bound; held in every simulated setting |
| 5 to 21 healthy scans | Shift by the local offset, 90/90 margin, age check, spread check | 95% average, worst real site 88% with 5 scans |
| 1 to 4 healthy scans | Shift + 90/90 margin, no checks possible | Holds only if the site's noise looks like training sites' |
| Patient scans with ages only | Offset from the upper quartile of patient errors, plus the expected bias from the share sick x years-seen rule | Within 1 point of healthy scans up to about 40% sick |
| Nothing | A width that already includes the spread between sites | 90.5% average over hospitals, not per hospital |

## Walkthrough on held-out ABIDE sites

`python scripts/new_site_demo.py MAX_MUN YALE NYU` treats each site as new and feeds
the recipe 0, 3, 8 or 22 of its healthy scans (or only its patients), then checks the
intervals on the rest. Full output, including each decision log:
`results/new_site_demo.md`.

- **YALE** (offset about -25%): with no local data 95% coverage but 13.4-year intervals;
  with 8 healthy scans 100% coverage at 9.9 years. Patients alone already give 9.6 years.
- **NYU** (104 healthy scans): every path holds 93% or more.
- **MAX_MUN** (ages 7 to 48, noise 1.7x the training scatter): no local data 69%,
  3 scans 76%, 8 scans 92%, but with intervals of 40+ years for adults. The recipe
  is honest here: the checks fire (age trend, wide scatter), and the model simply
  cannot place adult ages precisely from these features.

## What it does not do

- It does not make the model more accurate; it makes its uncertainty honest.
- The 1-to-4-scan and patient-only paths rest on assumptions the logs state.
- A 3D CNN on images, or a model trained on more adults (OpenBHB), would narrow the
  adult intervals; the recipe would wrap it the same way.
