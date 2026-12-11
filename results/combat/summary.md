# ComBat harmonization vs output shift (10 local healthy scans)

17 held-out sites, 200 random draws of the 10 local scans each. 'Draws below 85%' is the share of draws whose coverage on the remaining scans fell below 85%; a method with exactly 90% coverage scores about 25% here from test-set noise alone.

| method                                          |   coverage (%) |   worst site (%) |   draws below 85% (%) |   width (yrs) |   error (yrs) |   leftover offset (% of age) |
|:------------------------------------------------|---------------:|-----------------:|----------------------:|--------------:|--------------:|-----------------------------:|
| no fix                                          |           84.6 |             58.2 |                  41.7 |          11.3 |           3.4 |                         13   |
| output shift, average                           |           90.1 |             69.6 |                  28.4 |          10.2 |           2.8 |                          0.6 |
| output shift, 90/90                             |           92.1 |             72.9 |                  21.4 |          11.1 |           2.8 |                          0.6 |
| ComBat, no age term                             |           84.4 |             11.5 |                  30.6 |          17.8 |           5.3 |                         30   |
| ComBat, location                                |           90   |             69.2 |                  25.9 |          11.5 |           3.3 |                          7.1 |
| ComBat, location + scale                        |           89.8 |             71.1 |                  30.1 |          11.5 |           3.3 |                          6.8 |
| ComBat, location + scale, true age (not usable) |           89.2 |             68.2 |                  29.8 |          12.2 |           3.4 |                          7.3 |

## Coverage by true-age band (%)

| method                                          |   <12 |   12-18 |   18-30 |   30+ |
|:------------------------------------------------|------:|--------:|--------:|------:|
| no fix                                          |  79.4 |    92.9 |    88.3 |  41.2 |
| output shift, average                           |  89.3 |    94.1 |    91.1 |  52.1 |
| output shift, 90/90                             |  92.4 |    95.6 |    93.2 |  56.6 |
| ComBat, no age term                             |  88.1 |    99.9 |    93.7 |  30   |
| ComBat, location                                |  89.9 |    94.4 |    95.3 |  49.7 |
| ComBat, location + scale                        |  88.4 |    93.6 |    93.7 |  53.3 |
| ComBat, location + scale, true age (not usable) |  92   |    94.1 |    93.8 |  50   |

## Coverage per site (%)

| site     |   no fix |   output shift, average |   output shift, 90/90 |   ComBat, no age term |   ComBat, location |   ComBat, location + scale |   ComBat, location + scale, true age (not usable) |
|:---------|---------:|------------------------:|----------------------:|----------------------:|-------------------:|---------------------------:|--------------------------------------------------:|
| CALTECH  |       74 |                      70 |                    74 |                    61 |                 74 |                         71 |                                                68 |
| KKI      |       83 |                      95 |                    96 |                    72 |                 90 |                         91 |                                                90 |
| LEUVEN_1 |      100 |                     100 |                   100 |                    90 |                100 |                        100 |                                               100 |
| LEUVEN_2 |       94 |                      93 |                    94 |                   100 |                 94 |                         94 |                                                94 |
| MAX_MUN  |       58 |                      71 |                    73 |                    55 |                 79 |                         81 |                                                78 |
| NYU      |       93 |                      94 |                    95 |                    99 |                 94 |                         93 |                                                95 |
| OHSU     |       59 |                     100 |                   100 |                    68 |                 98 |                         96 |                                                94 |
| OLIN     |       93 |                      93 |                    94 |                   100 |                100 |                         95 |                                                94 |
| PITT     |       92 |                      88 |                    93 |                    97 |                 99 |                        100 |                                                99 |
| SBL      |      100 |                     100 |                   100 |                    12 |                 69 |                         80 |                                                72 |
| SDSU     |      100 |                     100 |                   100 |                   100 |                100 |                        100 |                                                99 |
| TRINITY  |       96 |                      95 |                    96 |                   100 |                 93 |                         90 |                                                89 |
| UCLA_1   |       93 |                      89 |                    93 |                    97 |                 83 |                         83 |                                                86 |
| UM_1     |       73 |                      88 |                    92 |                    98 |                 88 |                         87 |                                                93 |
| UM_2     |       76 |                      77 |                    82 |                    98 |                 82 |                         85 |                                                88 |
| USM      |       83 |                      81 |                    84 |                    93 |                 89 |                         85 |                                                82 |
| YALE     |       68 |                      98 |                   100 |                    95 |                 95 |                         95 |                                                95 |
