# Second-stage results

All numbers: leave one ABIDE site out, train on healthy controls from the other sites, test at the held-out site. Target coverage is 90%.

## 1. How many healthy local scans are enough?

Local-only calibration needs 22 scans before it can promise 90% coverage with 90% confidence (order-statistic bound, Vovk 2012), and 9 scans for an average 90%.

### k = 5 local healthy scans (17 sites, 200 random draws of the local scans per site)

| method                                    |   mean |   worst |   share of draws below 85% |   noise floor for that share |   median width (yrs) |
|:------------------------------------------|-------:|--------:|---------------------------:|-----------------------------:|---------------------:|
| no fix                                    |   84.7 |    59.4 |                       47.1 |                         18.7 |                 11.2 |
| shift, source width                       |   86.7 |    62   |                       35.6 |                         18.8 |                  9.7 |
| shift, + offset error (average guarantee) |   89.9 |    66.5 |                       27.1 |                         18.8 |                 10.7 |
| site-aware width, no local scans          |   90.5 |    68.8 |                       23.5 |                         18.7 |                 12.9 |
| shift, 90/90 guarantee                    |   92.8 |    71.6 |                       17.6 |                         18.8 |                 12.3 |
| shift, 90/90 guarantee, adaptive          |   94.4 |    83.6 |                       11   |                         18.8 |                 12.8 |
| shift, 90/90 guarantee, age-corrected     |   94.5 |    85   |                        9.6 |                         18.8 |                 18.2 |
| shift, 90/90, adaptive + spread check     |   95.4 |    87.9 |                        8.3 |                         18.8 |                 13.3 |
| local scans only, 90/90 guarantee         |  100   |   100   |                        0   |                         18.8 |                inf   |
| local scans only                          |  100   |   100   |                        0   |                         18.8 |                inf   |

### k = 10 local healthy scans (17 sites, 200 random draws of the local scans per site)

| method                                    |   mean |   worst |   share of draws below 85% |   noise floor for that share |   median width (yrs) |
|:------------------------------------------|-------:|--------:|---------------------------:|-----------------------------:|---------------------:|
| no fix                                    |   84.7 |    59.4 |                       47.1 |                         18.7 |                 11.2 |
| shift, source width                       |   88.3 |    66.2 |                       34.3 |                         25.4 |                  9.7 |
| site-aware width, no local scans          |   90.5 |    68.8 |                       23.5 |                         18.7 |                 12.9 |
| shift, + offset error (average guarantee) |   90.1 |    69.2 |                       28.9 |                         25.4 |                 10.2 |
| shift, 90/90 guarantee                    |   92   |    71.6 |                       22.2 |                         25.4 |                 11.2 |
| shift, 90/90 guarantee, adaptive          |   94   |    77.5 |                       11.7 |                         25.4 |                 11.9 |
| shift, 90/90 guarantee, age-corrected     |   93.6 |    79.5 |                       13.1 |                         25.4 |                 16   |
| shift, 90/90, adaptive + spread check     |   94.6 |    80   |                       10.3 |                         25.4 |                 12.4 |
| local scans only                          |   90.7 |    89.8 |                       25.2 |                         25.4 |                 13.2 |
| local scans only, 90/90 guarantee         |  100   |   100   |                        0   |                         25.4 |                inf   |

The noise floor is the share a method with exactly 90% coverage would still show, because each site has only a handful of test scans.

Share of draws where the adaptive method switched to the age-corrected interval (k=10): CALTECH 100%, MAX_MUN 99%, USM 96%, SBL 82%, PITT 71%, UM_2 64%, NYU 35%, OHSU 34%, KKI 31%, YALE 30%, UM_1 22%, TRINITY 20%, LEUVEN_2 10%, UCLA_1 5%, OLIN 4%, SDSU 2%, LEUVEN_1 1%

## 2. Calibrating on the hospital's own patient scans

16 sites with at least 10 autism scans. A share of the patients gets a simulated disease that makes the brain look older; no healthy scans are used.

### Disease adds 3 years

|                                           |   offset error (%) |   control coverage |   sick flagged |   sick minus healthy patient gap (yrs) |   worst-site control coverage |
|:------------------------------------------|-------------------:|-------------------:|---------------:|---------------------------------------:|------------------------------:|
| (0.0, '10 healthy local scans')           |                3.7 |               89.3 |          nan   |                                  nan   |                          68.4 |
| (0.0, 'no fix')                           |               13.4 |               83.3 |          nan   |                                  nan   |                          59.4 |
| (0.0, 'patients, mean')                   |                5   |               91.2 |          nan   |                                  nan   |                          71.9 |
| (0.0, 'patients, median')                 |                5.1 |               91.1 |          nan   |                                  nan   |                          68.8 |
| (0.0, 'patients, two-group model')        |                9.6 |               86.5 |          nan   |                                  nan   |                          31.6 |
| (0.0, 'patients, upper quartile matched') |                6   |               89.7 |          nan   |                                  nan   |                          68.8 |
| (0.2, '10 healthy local scans')           |                3.7 |               89.3 |           18.1 |                                    2.9 |                          68.1 |
| (0.2, 'no fix')                           |               13.4 |               83.3 |           26.3 |                                    2.9 |                          59.4 |
| (0.2, 'patients, mean')                   |                4.3 |               90.3 |           14.8 |                                    2.8 |                          72.8 |
| (0.2, 'patients, median')                 |                4.9 |               90.6 |           15.9 |                                    2.9 |                          71.6 |
| (0.2, 'patients, two-group model')        |                8.8 |               85.9 |           24.2 |                                    3.1 |                          33.1 |
| (0.2, 'patients, upper quartile matched') |                5.5 |               89.8 |           15.8 |                                    2.9 |                          69.6 |
| (0.4, '10 healthy local scans')           |                3.7 |               89.5 |           18.4 |                                    3   |                          70.1 |
| (0.4, 'no fix')                           |               13.4 |               83.3 |           26.7 |                                    3.1 |                          59.4 |
| (0.4, 'patients, mean')                   |                6.1 |               89.1 |           11.5 |                                    2.9 |                          72   |
| (0.4, 'patients, median')                 |                6.8 |               89.5 |           11.9 |                                    2.9 |                          71.6 |
| (0.4, 'patients, two-group model')        |               10.4 |               84.5 |           24   |                                    3.2 |                          34.9 |
| (0.4, 'patients, upper quartile matched') |                6.7 |               89.3 |           12.8 |                                    2.9 |                          70.9 |
| (0.6, '10 healthy local scans')           |                3.7 |               89.4 |           18   |                                    2.9 |                          68.8 |
| (0.6, 'no fix')                           |               13.4 |               83.3 |           26.2 |                                    2.9 |                          59.4 |
| (0.6, 'patients, mean')                   |                9.2 |               87.4 |            8.1 |                                    2.7 |                          70.8 |
| (0.6, 'patients, median')                 |                9.7 |               87.6 |            8.2 |                                    2.7 |                          67.8 |
| (0.6, 'patients, two-group model')        |               11.6 |               84.5 |           19.8 |                                    3   |                          36.4 |
| (0.6, 'patients, upper quartile matched') |                9.1 |               87.7 |            9.3 |                                    2.7 |                          69.8 |
| (0.8, '10 healthy local scans')           |                3.8 |               89.1 |           17.8 |                                    3   |                          67.4 |
| (0.8, 'no fix')                           |               13.4 |               83.3 |           26.3 |                                    3.1 |                          59.4 |
| (0.8, 'patients, mean')                   |               12.8 |               84.4 |            6.5 |                                    2.7 |                          62.6 |
| (0.8, 'patients, median')                 |               13   |               85   |            6.2 |                                    2.7 |                          63.6 |
| (0.8, 'patients, two-group model')        |               13.8 |               83.1 |           16.3 |                                    2.9 |                          35.4 |
| (0.8, 'patients, upper quartile matched') |               13.2 |               84.3 |            6.8 |                                    2.7 |                          65   |

### Disease adds 5 years

|                                           |   offset error (%) |   control coverage |   sick flagged |   sick minus healthy patient gap (yrs) |   worst-site control coverage |
|:------------------------------------------|-------------------:|-------------------:|---------------:|---------------------------------------:|------------------------------:|
| (0.0, '10 healthy local scans')           |                3.7 |               89.3 |          nan   |                                  nan   |                          68.4 |
| (0.0, 'no fix')                           |               13.4 |               83.3 |          nan   |                                  nan   |                          59.4 |
| (0.0, 'patients, mean')                   |                5   |               91.2 |          nan   |                                  nan   |                          71.9 |
| (0.0, 'patients, median')                 |                5.1 |               91.1 |          nan   |                                  nan   |                          68.8 |
| (0.0, 'patients, two-group model')        |                9.6 |               86.5 |          nan   |                                  nan   |                          31.6 |
| (0.0, 'patients, upper quartile matched') |                6   |               89.7 |          nan   |                                  nan   |                          68.8 |
| (0.2, '10 healthy local scans')           |                3.7 |               89.5 |           35.9 |                                    4.9 |                          69.5 |
| (0.2, 'no fix')                           |               13.4 |               83.3 |           48.6 |                                    5   |                          59.4 |
| (0.2, 'patients, mean')                   |                5.3 |               89.6 |           25.6 |                                    4.7 |                          73.1 |
| (0.2, 'patients, median')                 |                5.4 |               90.3 |           30.3 |                                    4.8 |                          71.8 |
| (0.2, 'patients, two-group model')        |                9.6 |               85.1 |           42.2 |                                    5.2 |                          33.1 |
| (0.2, 'patients, upper quartile matched') |                5.6 |               89.7 |           30.6 |                                    4.9 |                          69.6 |
| (0.4, '10 healthy local scans')           |                3.7 |               89.4 |           37.2 |                                    5   |                          69.1 |
| (0.4, 'no fix')                           |               13.4 |               83.3 |           49.6 |                                    5   |                          59.4 |
| (0.4, 'patients, mean')                   |                9.8 |               87   |           18.3 |                                    4.6 |                          69.7 |
| (0.4, 'patients, median')                 |                9.8 |               87.1 |           20.9 |                                    4.6 |                          65.9 |
| (0.4, 'patients, two-group model')        |               11.5 |               84.1 |           39.9 |                                    5.2 |                          37.8 |
| (0.4, 'patients, upper quartile matched') |                7.5 |               88.8 |           24.5 |                                    4.8 |                          71   |
| (0.6, '10 healthy local scans')           |                3.6 |               89.4 |           37   |                                    5   |                          69.5 |
| (0.6, 'no fix')                           |               13.4 |               83.3 |           49   |                                    5   |                          59.4 |
| (0.6, 'patients, mean')                   |               15.7 |               81.7 |           11.6 |                                    4.3 |                          55   |
| (0.6, 'patients, median')                 |               17.4 |               79.7 |           11.6 |                                    4.3 |                          53.5 |
| (0.6, 'patients, two-group model')        |               14.1 |               82.2 |           35.1 |                                    5   |                          44.3 |
| (0.6, 'patients, upper quartile matched') |               12.7 |               84.4 |           16.7 |                                    4.5 |                          64.1 |
| (0.8, '10 healthy local scans')           |                3.6 |               89.4 |           36.8 |                                    5   |                          69   |
| (0.8, 'no fix')                           |               13.4 |               83.3 |           49   |                                    5   |                          59.4 |
| (0.8, 'patients, mean')                   |               22.1 |               74.8 |            7.9 |                                    4.1 |                          43.6 |
| (0.8, 'patients, median')                 |               23.7 |               72.6 |            6.9 |                                    4.1 |                          38   |
| (0.8, 'patients, two-group model')        |               18.1 |               77.7 |           25.7 |                                    4.7 |                          51.2 |
| (0.8, 'patients, upper quartile matched') |               21.2 |               74   |            9.7 |                                    4.2 |                          46.2 |

### Disease adds 8 years

|                                           |   offset error (%) |   control coverage |   sick flagged |   sick minus healthy patient gap (yrs) |   worst-site control coverage |
|:------------------------------------------|-------------------:|-------------------:|---------------:|---------------------------------------:|------------------------------:|
| (0.0, '10 healthy local scans')           |                3.7 |               89.3 |          nan   |                                  nan   |                          68.4 |
| (0.0, 'no fix')                           |               13.4 |               83.3 |          nan   |                                  nan   |                          59.4 |
| (0.0, 'patients, mean')                   |                5   |               91.2 |          nan   |                                  nan   |                          71.9 |
| (0.0, 'patients, median')                 |                5.1 |               91.1 |          nan   |                                  nan   |                          68.8 |
| (0.0, 'patients, two-group model')        |                9.6 |               86.5 |          nan   |                                  nan   |                          31.6 |
| (0.0, 'patients, upper quartile matched') |                6   |               89.7 |          nan   |                                  nan   |                          68.8 |
| (0.2, '10 healthy local scans')           |                3.7 |               89.5 |           66   |                                    8   |                          69.8 |
| (0.2, 'no fix')                           |               13.4 |               83.3 |           69.6 |                                    8.1 |                          59.4 |
| (0.2, 'patients, mean')                   |                7.5 |               88.3 |           52.1 |                                    7.5 |                          71.1 |
| (0.2, 'patients, median')                 |                6   |               90   |           60.5 |                                    7.7 |                          72.1 |
| (0.2, 'patients, two-group model')        |                9.3 |               85.9 |           74.2 |                                    8.5 |                          42.1 |
| (0.2, 'patients, upper quartile matched') |                5.7 |               89.7 |           63.2 |                                    7.8 |                          69.6 |
| (0.4, '10 healthy local scans')           |                3.7 |               89.3 |           65.6 |                                    7.9 |                          69.6 |
| (0.4, 'no fix')                           |               13.4 |               83.3 |           69   |                                    8   |                          59.4 |
| (0.4, 'patients, mean')                   |               15.7 |               81.4 |           32.7 |                                    6.9 |                          55.5 |
| (0.4, 'patients, median')                 |               14.2 |               81.7 |           40   |                                    7.1 |                          54.6 |
| (0.4, 'patients, two-group model')        |               10.3 |               85.2 |           71.8 |                                    8.3 |                          50.1 |
| (0.4, 'patients, upper quartile matched') |                8.6 |               88   |           52.9 |                                    7.5 |                          68.1 |
| (0.6, '10 healthy local scans')           |                3.7 |               89.4 |           65.8 |                                    7.9 |                          69.1 |
| (0.6, 'no fix')                           |               13.4 |               83.3 |           68.8 |                                    8   |                          59.4 |
| (0.6, 'patients, mean')                   |               25.2 |               69.5 |           18.4 |                                    6.4 |                          36   |
| (0.6, 'patients, median')                 |               29   |               62.6 |           17.2 |                                    6.2 |                          31.5 |
| (0.6, 'patients, two-group model')        |               12   |               82.7 |           65.9 |                                    8.1 |                          59.9 |
| (0.6, 'patients, upper quartile matched') |               16.8 |               78.7 |           35.5 |                                    6.9 |                          51.9 |
| (0.8, '10 healthy local scans')           |                3.6 |               89.6 |           65.8 |                                    7.8 |                          70.1 |
| (0.8, 'no fix')                           |               13.4 |               83.3 |           69   |                                    7.9 |                          59.4 |
| (0.8, 'patients, mean')                   |               35.7 |               52.9 |            9.6 |                                    5.8 |                          20.3 |
| (0.8, 'patients, median')                 |               40.5 |               45.5 |            7.6 |                                    5.6 |                          15.2 |
| (0.8, 'patients, two-group model')        |               19.4 |               71.4 |           49.2 |                                    7.4 |                          37.6 |
| (0.8, 'patients, upper quartile matched') |               33.4 |               55.1 |           15.1 |                                    6   |                          22.8 |

Warning sign with no healthy scans: size of the offset estimated from patients vs no-fix coverage across 16 sites, Spearman rho = -0.64.

## 3. Age-fair intervals

Every method uses the same 10 healthy local scans for the site offset; only the interval shape differs.

| method                                               |   overall |   median width (yrs) |   <12 |   12-18 |   18-30 |   30+ |
|:-----------------------------------------------------|----------:|---------------------:|------:|--------:|--------:|------:|
| shift, one width for all ages                        |      90.2 |                 10.2 |  89.8 |    94.3 |    91.1 |  51.9 |
| shift, width by predicted age                        |      90.3 |                 10.2 |  87   |    94.3 |    92   |  57.1 |
| age-corrected, one width                             |      90.8 |                 14.1 |  82.5 |    91   |    89.7 |  85.9 |
| age-corrected, width by true age (label-conditional) |      90.6 |                 13.3 |  87.9 |    90.3 |    86.6 |  82.7 |

Test scans per draw, summed over sites: <12: 75, 12-18: 137, 18-30: 82, 30+: 21
