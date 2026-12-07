# Patient calibration with disease in the brain measurements

16 sites, 100 draws per setting. 'Years the model sees' is the average increase in predicted age for a sick patient.

## How many years the model sees

|                   |   years seen |
|:------------------|-------------:|
| ('aging', 3.0)    |         2.07 |
| ('aging', 5.0)    |         3.39 |
| ('aging', 8.0)    |         5.3  |
| ('atrophy', 0.05) |         0.33 |
| ('atrophy', 0.1)  |         0.65 |
| ('atrophy', 0.2)  |         1.28 |
| ('uniform', 3.0)  |         3    |
| ('uniform', 5.0)  |         5    |
| ('uniform', 8.0)  |         8    |

## Disease: 8 years of normal aging in the measurements

|                                           |   offset error (%) |   control coverage (%) |   sick flagged, either side (%) |
|:------------------------------------------|-------------------:|-----------------------:|--------------------------------:|
| (0.0, '10 healthy local scans')           |                3.8 |                   89.2 |                           nan   |
| (0.0, 'patients, mean')                   |                5   |                   91.2 |                           nan   |
| (0.0, 'patients, two-group model')        |                9.6 |                   86.5 |                           nan   |
| (0.0, 'patients, upper quartile matched') |                6   |                   89.7 |                           nan   |
| (0.2, '10 healthy local scans')           |                3.7 |                   89.4 |                            42.6 |
| (0.2, 'patients, mean')                   |                5.5 |                   89.4 |                            33.1 |
| (0.2, 'patients, two-group model')        |                9.8 |                   85.3 |                            46.5 |
| (0.2, 'patients, upper quartile matched') |                5.7 |                   89.7 |                            38.6 |
| (0.4, '10 healthy local scans')           |                3.7 |                   89.4 |                            43   |
| (0.4, 'patients, mean')                   |               10.3 |                   86.2 |                            24.1 |
| (0.4, 'patients, two-group model')        |               11.2 |                   84.4 |                            43.3 |
| (0.4, 'patients, upper quartile matched') |                7.3 |                   89   |                            32.4 |
| (0.6, '10 healthy local scans')           |                3.7 |                   89.5 |                            43   |
| (0.6, 'patients, mean')                   |               16.4 |                   80.9 |                            18.5 |
| (0.6, 'patients, two-group model')        |               13.2 |                   82.3 |                            40.7 |
| (0.6, 'patients, upper quartile matched') |               11.5 |                   85.2 |                            25.1 |
| (0.8, '10 healthy local scans')           |                3.7 |                   89.5 |                            42.9 |
| (0.8, 'patients, mean')                   |               23.1 |                   73.1 |                            16   |
| (0.8, 'patients, two-group model')        |               17.1 |                   77.5 |                            33   |
| (0.8, 'patients, upper quartile matched') |               19.6 |                   75.7 |                            18.3 |

## Disease: Alzheimer's-like atrophy, 20% regional loss

|                                           |   offset error (%) |   control coverage (%) |   sick flagged, either side (%) |
|:------------------------------------------|-------------------:|-----------------------:|--------------------------------:|
| (0.0, '10 healthy local scans')           |                3.8 |                   89.2 |                           nan   |
| (0.0, 'patients, mean')                   |                5   |                   91.2 |                           nan   |
| (0.0, 'patients, two-group model')        |                9.6 |                   86.5 |                           nan   |
| (0.0, 'patients, upper quartile matched') |                6   |                   89.7 |                           nan   |
| (0.2, '10 healthy local scans')           |                3.7 |                   89.4 |                            12.2 |
| (0.2, 'patients, mean')                   |                4.6 |                   90.7 |                            10.7 |
| (0.2, 'patients, two-group model')        |                8.9 |                   86.2 |                            16.8 |
| (0.2, 'patients, upper quartile matched') |                5.9 |                   89.6 |                            11.4 |
| (0.4, '10 healthy local scans')           |                3.7 |                   89.4 |                            11.8 |
| (0.4, 'patients, mean')                   |                4.5 |                   90.4 |                             9.1 |
| (0.4, 'patients, two-group model')        |                8.5 |                   86.6 |                            14.7 |
| (0.4, 'patients, upper quartile matched') |                6   |                   89.6 |                            10.2 |
| (0.6, '10 healthy local scans')           |                3.7 |                   89.5 |                            11.8 |
| (0.6, 'patients, mean')                   |                4.6 |                   90   |                             8.9 |
| (0.6, 'patients, two-group model')        |                8   |                   87.1 |                            13.8 |
| (0.6, 'patients, upper quartile matched') |                6.3 |                   89.4 |                             9.9 |
| (0.8, '10 healthy local scans')           |                3.7 |                   89.5 |                            11.7 |
| (0.8, 'patients, mean')                   |                5.2 |                   89.2 |                            10   |
| (0.8, 'patients, two-group model')        |                8.2 |                   87.2 |                            13.3 |
| (0.8, 'patients, upper quartile matched') |                6.8 |                   89   |                            10.5 |

## Rule: extra offset bias of the patient mean vs share sick x years the model sees

A straight line fits it: bias (% of age) = 5.11 x (share sick x years seen) + 0.38, r = 0.998.

|                        |   extra bias (% of age) |   share sick x years seen |
|:-----------------------|------------------------:|--------------------------:|
| ('aging', 3.0, 0.2)    |                    2.41 |                      0.41 |
| ('aging', 3.0, 0.4)    |                    4.84 |                      0.83 |
| ('aging', 3.0, 0.6)    |                    7.19 |                      1.24 |
| ('aging', 3.0, 0.8)    |                    9.57 |                      1.66 |
| ('aging', 5.0, 0.2)    |                    3.81 |                      0.68 |
| ('aging', 5.0, 0.4)    |                    7.57 |                      1.36 |
| ('aging', 5.0, 0.6)    |                   11.44 |                      2.04 |
| ('aging', 5.0, 0.8)    |                   15.02 |                      2.71 |
| ('aging', 8.0, 0.2)    |                    5.69 |                      1.06 |
| ('aging', 8.0, 0.4)    |                   11.15 |                      2.12 |
| ('aging', 8.0, 0.6)    |                   16.75 |                      3.18 |
| ('aging', 8.0, 0.8)    |                   22.38 |                      4.24 |
| ('atrophy', 0.05, 0.2) |                    0.36 |                      0.07 |
| ('atrophy', 0.05, 0.4) |                    0.74 |                      0.13 |
| ('atrophy', 0.05, 0.6) |                    1.1  |                      0.2  |
| ('atrophy', 0.05, 0.8) |                    1.45 |                      0.26 |
| ('atrophy', 0.1, 0.2)  |                    0.71 |                      0.13 |
| ('atrophy', 0.1, 0.4)  |                    1.42 |                      0.26 |
| ('atrophy', 0.1, 0.6)  |                    2.15 |                      0.39 |
| ('atrophy', 0.1, 0.8)  |                    2.84 |                      0.52 |
| ('atrophy', 0.2, 0.2)  |                    1.38 |                      0.26 |
| ('atrophy', 0.2, 0.4)  |                    2.73 |                      0.51 |
| ('atrophy', 0.2, 0.6)  |                    4.11 |                      0.77 |
| ('atrophy', 0.2, 0.8)  |                    5.5  |                      1.02 |
| ('uniform', 3.0, 0.2)  |                    3.43 |                      0.6  |
| ('uniform', 3.0, 0.4)  |                    6.89 |                      1.2  |
| ('uniform', 3.0, 0.6)  |                   10.23 |                      1.8  |
| ('uniform', 3.0, 0.8)  |                   13.65 |                      2.4  |
| ('uniform', 5.0, 0.2)  |                    5.44 |                      1    |
| ('uniform', 5.0, 0.4)  |                   10.79 |                      2    |
| ('uniform', 5.0, 0.6)  |                   16.32 |                      3    |
| ('uniform', 5.0, 0.8)  |                   21.46 |                      4    |
| ('uniform', 8.0, 0.2)  |                    8.14 |                      1.6  |
| ('uniform', 8.0, 0.4)  |                   15.96 |                      3.2  |
| ('uniform', 8.0, 0.6)  |                   23.97 |                      4.8  |
| ('uniform', 8.0, 0.8)  |                   32.05 |                      6.4  |
