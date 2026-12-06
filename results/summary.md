### Coverage of 90% intervals, all 17 test sites

| method                            |   sites |   mean_coverage |   worst_site |   sites_below_80 |   sites_ci_below_90 |   median_width_years |   share_infinite |
|:----------------------------------|--------:|----------------:|-------------:|-----------------:|--------------------:|---------------------:|-----------------:|
| familiar sites                    |      17 |            90.3 |         88.9 |                0 |                   0 |                 11.2 |              0   |
| familiar sites, age-matched       |      17 |            89.6 |         53   |                3 |                   2 |                 11.4 |              0   |
| no fix                            |      17 |            86.6 |         61.6 |                5 |                   5 |                 11.6 |              0   |
| reweighted C=0.003                |      17 |            87   |         62.8 |                5 |                   5 |                 11.7 |              0.2 |
| reweighted C=0.01                 |      17 |            87.9 |         63.7 |                4 |                   4 |                 11.9 |              0.3 |
| reweighted C=0.03                 |      17 |            88.9 |         66.4 |                4 |                   4 |                 12.4 |              3.9 |
| reweighted C=0.1                  |      17 |            90.1 |         70.2 |                3 |                   2 |                 13.2 |             14.2 |
| reweighted C=0.3                  |      17 |            91   |         74.1 |                3 |                   2 |                 14   |             21.9 |
| reweighted C=1                    |      17 |            91.1 |         74   |                2 |                   2 |                 14.4 |             25.7 |
| local recalibration, k=5          |      17 |           100   |        100   |                0 |                   0 |                inf   |            100   |
| local shift, k=5                  |      17 |            90.4 |         67.4 |                2 |                   1 |                 11.2 |              0   |
| hybrid (shift + reweighted), k=5  |      17 |            91.3 |         69.4 |                2 |                   1 |                 11.5 |              0.3 |
| local recalibration, k=10         |      17 |            89.8 |         85   |                0 |                   0 |                 13.1 |              0   |
| local shift, k=10                 |      17 |            92.1 |         74.3 |                2 |                   1 |                 11.3 |              0   |
| hybrid (shift + reweighted), k=10 |      17 |            93   |         74.8 |                2 |                   1 |                 11.6 |              0.4 |
| local recalibration, k=15         |      10 |            93.7 |         91.5 |                0 |                   0 |                 15.1 |              0   |
| local shift, k=15                 |      10 |            89.7 |         71.2 |                1 |                   1 |                 11.2 |              0   |
| hybrid (shift + reweighted), k=15 |      10 |            90.6 |         72.1 |                1 |                   1 |                 11.5 |              0.5 |
| local recalibration, k=20         |       7 |            91.1 |         88.6 |                0 |                   0 |                 12.8 |              0   |
| local shift, k=20                 |       7 |            90.3 |         80.8 |                0 |                   0 |                 11.3 |              0   |
| hybrid (shift + reweighted), k=20 |       7 |            91.7 |         81.7 |                0 |                   0 |                 11.5 |              0.5 |
| local recalibration, k=30         |       3 |            88.9 |         88   |                0 |                   0 |                 11.4 |              0   |
| local shift, k=30                 |       3 |            91.5 |         89   |                0 |                   0 |                 10.7 |              0   |
| hybrid (shift + reweighted), k=30 |       3 |            93.4 |         91   |                0 |                   0 |                 10.8 |              0.9 |

### Coverage of 90% intervals, the 7 sites with 25+ healthy scans (k up to 20)

| method                            |   sites |   mean_coverage |   worst_site |   sites_below_80 |   sites_ci_below_90 |   median_width_years |   share_infinite |
|:----------------------------------|--------:|----------------:|-------------:|-----------------:|--------------------:|---------------------:|-----------------:|
| familiar sites                    |       7 |            90.1 |         89.3 |                0 |                   0 |                 11.1 |              0   |
| familiar sites, age-matched       |       7 |            91.8 |         79.5 |                1 |                   1 |                 11.6 |              0   |
| no fix                            |       7 |            85.8 |         61.6 |                2 |                   2 |                 11.6 |              0   |
| reweighted C=0.003                |       7 |            86.5 |         62.8 |                1 |                   2 |                 11.7 |              0.3 |
| reweighted C=0.01                 |       7 |            86.9 |         63.7 |                1 |                   2 |                 11.8 |              0.4 |
| reweighted C=0.03                 |       7 |            87.6 |         66.4 |                1 |                   2 |                 12.2 |              2   |
| reweighted C=0.1                  |       7 |            88.4 |         70.2 |                1 |                   1 |                 13   |              8.2 |
| reweighted C=0.3                  |       7 |            89.1 |         74.1 |                1 |                   1 |                 13.6 |             14.2 |
| reweighted C=1                    |       7 |            89.2 |         75.9 |                1 |                   1 |                 14   |             17.5 |
| local recalibration, k=5          |       7 |           100   |        100   |                0 |                   0 |                inf   |            100   |
| local shift, k=5                  |       7 |            86.1 |         67.4 |                1 |                   1 |                 11.5 |              0   |
| hybrid (shift + reweighted), k=5  |       7 |            87.4 |         69.4 |                1 |                   1 |                 11.7 |              0.5 |
| local recalibration, k=10         |       7 |            90.9 |         88.3 |                0 |                   0 |                 13.3 |              0   |
| local shift, k=10                 |       7 |            89.3 |         74.3 |                1 |                   1 |                 11.5 |              0   |
| hybrid (shift + reweighted), k=10 |       7 |            90.5 |         74.8 |                1 |                   1 |                 11.7 |              0.5 |
| local recalibration, k=15         |       7 |            93.8 |         91.5 |                0 |                   0 |                 15.3 |              0   |
| local shift, k=15                 |       7 |            88.9 |         71.2 |                1 |                   1 |                 11.5 |              0   |
| hybrid (shift + reweighted), k=15 |       7 |            90.1 |         72.1 |                1 |                   1 |                 11.6 |              0.5 |
| local recalibration, k=20         |       7 |            91.1 |         88.6 |                0 |                   0 |                 12.8 |              0   |
| local shift, k=20                 |       7 |            90.3 |         80.8 |                0 |                   0 |                 11.3 |              0   |
| hybrid (shift + reweighted), k=20 |       7 |            91.7 |         81.7 |                0 |                   0 |                 11.5 |              0.5 |
| local recalibration, k=30         |       3 |            88.9 |         88   |                0 |                   0 |                 11.4 |              0   |
| local shift, k=30                 |       3 |            91.5 |         89   |                0 |                   0 |                 10.7 |              0   |
| hybrid (shift + reweighted), k=30 |       3 |            93.4 |         91   |                0 |                   0 |                 10.8 |              0.9 |

### Per-site coverage (%), 20 random splits each

| site     |   healthy_scans |   familiar sites, age-matched |   no fix |   reweighted C=0.01 |   reweighted C=0.3 |   local shift, k=5 |   local shift, k=10 |   local recalibration, k=10 |
|:---------|----------------:|------------------------------:|---------:|--------------------:|-------------------:|-------------------:|--------------------:|----------------------------:|
| CALTECH  |              19 |                            78 |       72 |                  73 |                 92 |                 76 |                  77 |                          92 |
| KKI      |              24 |                            88 |       80 |                  79 |                 79 |                 94 |                  94 |                          88 |
| LEUVEN_1 |              15 |                            94 |       99 |                 100 |                100 |                 98 |                  98 |                          87 |
| LEUVEN_2 |              20 |                            97 |       95 |                  95 |                 97 |                 94 |                  94 |                          85 |
| MAX_MUN  |              32 |                            80 |       62 |                  64 |                 74 |                 67 |                  74 |                          90 |
| NYU      |             104 |                            91 |       93 |                  92 |                 89 |                 94 |                  95 |                          90 |
| OHSU     |              15 |                            87 |       71 |                  72 |                 74 |                 98 |                 100 |                          94 |
| OLIN     |              15 |                            94 |       97 |                  97 |                 97 |                 96 |                  98 |                          87 |
| PITT     |              27 |                            94 |       94 |                  95 |                 97 |                 89 |                  90 |                          91 |
| SBL      |              15 |                            53 |       99 |                 100 |                100 |                100 |                 100 |                          90 |
| SDSU     |              19 |                            93 |      100 |                 100 |                100 |                100 |                 100 |                          90 |
| TRINITY  |              25 |                            99 |       96 |                  96 |                 96 |                 92 |                  97 |                          93 |
| UCLA_1   |              28 |                            96 |       95 |                  96 |                 92 |                 90 |                  94 |                          94 |
| UM_1     |              53 |                            95 |       78 |                  81 |                 84 |                 86 |                  87 |                          88 |
| UM_2     |              21 |                            97 |       87 |                  89 |                 92 |                 80 |                  83 |                          90 |
| USM      |              35 |                            88 |       84 |                  85 |                 92 |                 84 |                  89 |                          91 |
| YALE     |              19 |                            99 |       72 |                  81 |                 92 |                 98 |                  98 |                          87 |

### Coverage by age band and sex (%)

|       |   familiar sites |   local shift, k=10 |   no fix |
|:------|-----------------:|--------------------:|---------:|
| <12   |             87.3 |                89.3 |     79.4 |
| 12-18 |             96.3 |                95.4 |     94.2 |
| 18-30 |             93.1 |                93.7 |     89.6 |
| 30+   |             53.3 |                58.4 |     50.6 |
| F     |             90.4 |                89.9 |     86   |
| M     |             90.2 |                91.4 |     86.6 |

### Patient stress test: site offset learned from 10 healthy vs 10 autism scans

|                                 |   mean_gap_years |   share_outside_healthy_interval |
|:--------------------------------|-----------------:|---------------------------------:|
| ('healthy controls', 'autism')  |           -0.715 |                            0.096 |
| ('healthy controls', 'control') |           -0.192 |                            0.093 |
| ('patients', 'autism')          |           -0.305 |                            0.093 |
| ('patients', 'control')         |            0.064 |                            0.095 |

### Reweighting diagnostics (ESS = effective number of calibration scans)

| method             |   median_ess |   share_infinite |
|:-------------------|-------------:|-----------------:|
| reweighted C=0.003 |      139.723 |            0.002 |
| reweighted C=0.01  |      109.927 |            0.003 |
| reweighted C=0.03  |       67.07  |            0.039 |
| reweighted C=0.1   |       40.34  |            0.142 |
| reweighted C=0.3   |       28.678 |            0.219 |
| reweighted C=1     |       22.833 |            0.257 |
