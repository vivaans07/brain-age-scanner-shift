# Stronger models and quantile regression

17 held-out sites. 'Pull toward mean age' is the within-site slope of error on log age (0 = none, 1 = predicts the same age for everyone).

| model                    |   error, familiar sites (yrs) |   error, new site (yrs) |   site offset (% of age) |   pull toward mean age |   coverage, no fix (%) |   worst site, no fix (%) |   coverage, 10-scan shift + 90/90 (%) |   worst site, shift (%) |   width, shift (yrs) |
|:-------------------------|------------------------------:|------------------------:|-------------------------:|-----------------------:|-----------------------:|-------------------------:|--------------------------------------:|------------------------:|---------------------:|
| ridge                    |                          2.92 |                    3.42 |                    12.93 |                   0.37 |                  84.74 |                    59.38 |                                 92.19 |                   72.55 |                11.17 |
| kernel SVR               |                          2.96 |                    3.94 |                    14.68 |                   0.49 |                  82.55 |                    20    |                                 92.02 |                   71.89 |                12.92 |
| gradient boosting        |                          3.09 |                    3.98 |                    15.16 |                   0.47 |                  83    |                    53.12 |                                 91.63 |                   72    |                13.27 |
| ridge + boosting average |                          2.85 |                    3.62 |                    13.86 |                   0.42 |                  84.63 |                    59.38 |                                 91.85 |                   72.32 |                12    |

Do models agree on which sites are shifted? Correlation of site offsets with ridge's: gradient boosting 0.64, kernel SVR 0.49, ridge + boosting average 0.89

## Age bands: CQR vs age-corrected inversion (both with the 10-scan shift)

| method                                  |   overall (%) |   median width (yrs) |   <12 |   12-18 |   18-30 |   30+ |
|:----------------------------------------|--------------:|---------------------:|------:|--------:|--------:|------:|
| CQR (boosting quantiles) + shift        |          97.9 |                 19.3 |  96.1 |    99.8 |    98.5 |  82.2 |
| age-corrected inversion (ridge) + shift |          90.5 |                 13.8 |  82.7 |    91   |    89.9 |  85.4 |
