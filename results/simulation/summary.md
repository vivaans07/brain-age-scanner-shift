# Simulated hospitals: do the guarantees hold?

2000 simulated hospitals per setting. Noise is resampled from real out-of-site residuals; each hospital gets an offset with ABIDE's between-site spread. Coverage at each hospital is computed exactly from 20,000 draws of its noise. A 90/90 method should leave at most 10% of hospitals below 90%.

Real ABIDE sites' noise width relative to the pooled width: UCLA_2 0.45, SDSU 0.57, YALE 0.61, OHSU 0.62, SBL 0.66, LEUVEN_1 0.70, LEUVEN_2 0.76, KKI 0.84, OLIN 0.85, TRINITY 0.89, PITT 0.93, UCLA_1 0.95, NYU 0.95, STANFORD 1.04, UM_2 1.09, USM 1.17, UM_1 1.18, CALTECH 1.38, MAX_MUN 1.72

## same noise as training sites

Share of hospitals below 90% coverage (%), by number of local scans k

| method                            |    3 |    5 |   10 |   22 |   40 |
|:----------------------------------|-----:|-----:|-----:|-----:|-----:|
| local scans only                  |  0   |  0   | 33.8 | 32.6 | 42.4 |
| local scans only, 90/90           |  0   |  0   |  0   |  8.6 |  7.8 |
| shift, 90/90 + local spread check | 11.4 |  4.5 |  5.3 |  6   |  6   |
| shift, 90/90 guarantee            | 11.4 |  9.7 | 10.8 | 10.6 | 11.5 |
| shift, average guarantee          | 29.5 | 28.6 | 20.6 | 49.2 | 27.5 |
| shift, source width               | 87.3 | 84.4 | 77.7 | 72.2 | 63.6 |

Average coverage (%)

| method                            |     3 |     5 |    10 |   22 |   40 |
|:----------------------------------|------:|------:|------:|-----:|-----:|
| local scans only                  | 100   | 100   |  91   | 91.6 | 90.3 |
| local scans only, 90/90           | 100   | 100   | 100   | 95.8 | 95.3 |
| shift, 90/90 + local spread check |  93.3 |  94.6 |  93.2 | 92.2 | 92.1 |
| shift, 90/90 guarantee            |  93.3 |  92.9 |  91.7 | 91   | 90.9 |
| shift, average guarantee          |  89.1 |  89.7 |  90.6 | 89.6 | 90.2 |
| shift, source width               |  84.1 |  86.4 |  88.2 | 89.2 | 89.7 |

## noise 30% wider at the new hospital

Share of hospitals below 90% coverage (%), by number of local scans k

| method                            |   3 |     5 |    10 |    22 |    40 |
|:----------------------------------|----:|------:|------:|------:|------:|
| local scans only                  |   0 |   0   |  34.4 |  32.3 |  41.9 |
| local scans only, 90/90           |   0 |   0   |   0   |   9.2 |   7.5 |
| shift, 90/90 + local spread check |  67 |  53.6 |  56.5 |  54.2 |  52.6 |
| shift, 90/90 guarantee            |  67 | 100   | 100   | 100   | 100   |
| shift, average guarantee          | 100 | 100   | 100   | 100   | 100   |
| shift, source width               | 100 | 100   | 100   | 100   | 100   |

Average coverage (%)

| method                            |     3 |     5 |    10 |   22 |   40 |
|:----------------------------------|------:|------:|------:|-----:|-----:|
| local scans only                  | 100   | 100   |  91   | 91.5 | 90.2 |
| local scans only, 90/90           | 100   | 100   | 100   | 95.8 | 95.2 |
| shift, 90/90 + local spread check |  85.6 |  90.4 |  89.3 | 89.2 | 89.3 |
| shift, 90/90 guarantee            |  85.6 |  85.1 |  83.5 | 82.5 | 82.3 |
| shift, average guarantee          |  81.5 |  80.3 |  80.6 | 80.2 | 80.9 |
| shift, source width               |  73.6 |  76   |  78.6 | 79.9 | 80.5 |

## noise skewed at the new hospital

Share of hospitals below 90% coverage (%), by number of local scans k

| method                            |   3 |   5 |   10 |    22 |    40 |
|:----------------------------------|----:|----:|-----:|------:|------:|
| local scans only                  |   0 |   0 |   37 |  34.8 |  42.8 |
| local scans only, 90/90           |   0 |   0 |    0 |  10.2 |   7.2 |
| shift, 90/90 + local spread check |   0 |   0 |   49 |  53   |  54   |
| shift, 90/90 guarantee            |   0 |   0 |  100 | 100   | 100   |
| shift, average guarantee          |  82 | 100 |  100 | 100   | 100   |
| shift, source width               | 100 | 100 |  100 | 100   | 100   |

Average coverage (%)

| method                            |     3 |     5 |    10 |   22 |   40 |
|:----------------------------------|------:|------:|------:|-----:|-----:|
| local scans only                  | 100   | 100   |  90.4 | 91.1 | 90.1 |
| local scans only, 90/90           | 100   | 100   | 100   | 95.5 | 95   |
| shift, 90/90 + local spread check |  93   |  93.7 |  91.5 | 90.1 | 90.1 |
| shift, 90/90 guarantee            |  93   |  91.2 |  88.1 | 85.8 | 85.6 |
| shift, average guarantee          |  89.8 |  87   |  85.6 | 84.6 | 84.1 |
| shift, source width               |  84.1 |  84.1 |  84.1 | 84.1 | 84.1 |

## noise width varies like real ABIDE sites

Share of hospitals below 90% coverage (%), by number of local scans k

| method                            |    3 |    5 |   10 |   22 |   40 |
|:----------------------------------|-----:|-----:|-----:|-----:|-----:|
| local scans only                  |  0   |  0   | 32.8 | 35   | 43   |
| local scans only, 90/90           |  0   |  0   |  0   | 10   |  7.8 |
| shift, 90/90 + local spread check | 15.6 |  8.7 | 14.1 | 15.2 | 16.3 |
| shift, 90/90 guarantee            | 15.6 | 17.9 | 25   | 27.5 | 29   |
| shift, average guarantee          | 27   | 32.2 | 32.7 | 30.3 | 33.4 |
| shift, source width               | 45.6 | 43.4 | 38   | 33.6 | 32.7 |

Average coverage (%)

| method                            |     3 |     5 |    10 |   22 |   40 |
|:----------------------------------|------:|------:|------:|-----:|-----:|
| local scans only                  | 100   | 100   |  91.3 | 91.3 | 90.3 |
| local scans only, 90/90           | 100   | 100   | 100   | 95.7 | 95.2 |
| shift, 90/90 + local spread check |  94.1 |  95.5 |  94.7 | 94.3 | 94.1 |
| shift, 90/90 guarantee            |  94.1 |  93.5 |  92.5 | 92   | 91.8 |
| shift, average guarantee          |  91.3 |  90.9 |  90.9 | 91.5 | 90.5 |
| shift, source width               |  87.1 |  88.3 |  89.8 | 90.7 | 90.8 |
