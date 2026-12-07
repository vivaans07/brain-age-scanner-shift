# New-site walkthrough

## MAX_MUN (32 healthy, 19 patient scans)

**no local data:** coverage 69% on 32 held-out healthy scans, median width 14.7 years.

- No local data: using a width that already includes the spread between sites. Average coverage holds over hospitals, not at this one.

**patient scans only:** coverage 69% on 32 held-out healthy scans, median width 17.6 years.

- No healthy scans; offset +37.1% of age estimated from the upper quartile of 19 patient scans. No formal guarantee.
- Expected extra offset error from disease: about 1.5% of age (30% sick x 1 years seen).
- Warning: the offset is large; coverage without this fix would likely be poor.

**3 healthy scans:** coverage 76% on 29 held-out healthy scans, median width 21.8 years.

- 3 healthy local scans: site offset +28.1% of age, 90/90 margin for the error in that estimate.

**8 healthy scans:** coverage 92% on 24 held-out healthy scans, median width 45.8 years.

- 8 healthy local scans: site offset +3.2% of age (after age correction), 90/90 margin for the error in that estimate.
- Age check: local errors do trend with age (p = 0.03); using the age-corrected interval.
- Spread check: local scatter is 0.88x training; widened by 1.00x.

**22 healthy scans, assumption-free:** coverage 100% on 10 held-out healthy scans, median width 47.8 years.

- 22 healthy local scans (>= 22): local-only calibration, 90% coverage with 90% confidence, no assumptions about other sites. It can be wide where the site offset is large; pass assumption_free=False for the narrower shift method.

**22 healthy scans, shift method:** coverage 100% on 10 held-out healthy scans, median width 56.8 years.

- 22 healthy local scans: site offset -1.6% of age (after age correction), 90/90 margin for the error in that estimate.
- Age check: local errors do trend with age (p = 0.00); using the age-corrected interval.
- Spread check: local scatter is 1.53x training; widened by 1.53x.

## YALE (19 healthy, 22 patient scans)

**no local data:** coverage 95% on 19 held-out healthy scans, median width 13.4 years.

- No local data: using a width that already includes the spread between sites. Average coverage holds over hospitals, not at this one.

**patient scans only:** coverage 95% on 19 held-out healthy scans, median width 9.6 years.

- No healthy scans; offset -17.6% of age estimated from the upper quartile of 22 patient scans. No formal guarantee.
- Expected extra offset error from disease: about 1.5% of age (30% sick x 1 years seen).
- Warning: the offset is large; coverage without this fix would likely be poor.

**3 healthy scans:** coverage 100% on 16 held-out healthy scans, median width 11.8 years.

- 3 healthy local scans: site offset -22.9% of age, 90/90 margin for the error in that estimate.

**8 healthy scans:** coverage 100% on 11 held-out healthy scans, median width 9.9 years.

- 8 healthy local scans: site offset -27.0% of age, 90/90 margin for the error in that estimate.
- Age check: local errors do not trend with age (p = 0.13); using the plain interval.
- Spread check: local scatter is 0.69x training; widened by 1.00x.

## NYU (104 healthy, 79 patient scans)

**no local data:** coverage 93% on 104 held-out healthy scans, median width 10.1 years.

- No local data: using a width that already includes the spread between sites. Average coverage holds over hospitals, not at this one.

**patient scans only:** coverage 94% on 104 held-out healthy scans, median width 10.6 years.

- No healthy scans; offset +19.5% of age estimated from the upper quartile of 79 patient scans. No formal guarantee.
- Expected extra offset error from disease: about 1.5% of age (30% sick x 1 years seen).
- Warning: the offset is large; coverage without this fix would likely be poor.

**3 healthy scans:** coverage 96% on 101 held-out healthy scans, median width 11.8 years.

- 3 healthy local scans: site offset +1.9% of age, 90/90 margin for the error in that estimate.

**8 healthy scans:** coverage 94% on 96 held-out healthy scans, median width 17.2 years.

- 8 healthy local scans: site offset +20.9% of age (after age correction), 90/90 margin for the error in that estimate.
- Age check: local errors do trend with age (p = 0.10); using the age-corrected interval.
- Spread check: local scatter is 0.82x training; widened by 1.00x.

**22 healthy scans, assumption-free:** coverage 100% on 82 held-out healthy scans, median width 20.8 years.

- 22 healthy local scans (>= 22): local-only calibration, 90% coverage with 90% confidence, no assumptions about other sites. It can be wide where the site offset is large; pass assumption_free=False for the narrower shift method.

**22 healthy scans, shift method:** coverage 99% on 82 held-out healthy scans, median width 20.4 years.

- 22 healthy local scans: site offset +16.0% of age (after age correction), 90/90 margin for the error in that estimate.
- Age check: local errors do trend with age (p = 0.01); using the age-corrected interval.
- Spread check: local scatter is 1.33x training; widened by 1.33x.
