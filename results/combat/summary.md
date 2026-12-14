# ComBat harmonization vs output shift (10 local healthy scans)

17 held-out sites, 200 random draws of the 10 local scans each. 'Draws below 85%' is the share of draws whose coverage on the remaining scans fell below 85%; a method with exactly 90% coverage scores about 25% here from test-set noise alone.

| method                                          |   coverage (%) |   worst site (%) |   draws below 85% (%) |   width (yrs) |   error (yrs) |   leftover offset (% of age) |
|:------------------------------------------------|---------------:|-----------------:|----------------------:|--------------:|--------------:|-----------------------------:|
| no fix                                          |           84.7 |             58.9 |                  41.5 |          11.3 |           3.4 |                         12.9 |
| output shift, average                           |           90.1 |             70.5 |                  28.8 |          10.2 |           2.8 |                          0.6 |
| output shift, 90/90                             |           92.2 |             72.8 |                  21.4 |          11.2 |           2.8 |                          0.6 |
| ComBat, no age term                             |           84.5 |             10.9 |                  30.6 |          17.9 |           5.3 |                         30.1 |
| ComBat, location                                |           90.1 |             69.6 |                  25.5 |          11.5 |           3.3 |                          7.2 |
| ComBat, location + scale                        |           89.9 |             71.9 |                  29.6 |          11.6 |           3.3 |                          6.9 |
| ComBat, location + output shift                 |           91.6 |             74.7 |                  23.2 |          10.9 |           2.9 |                          0.6 |
| ComBat, location + scale, true age (not usable) |           89.6 |             71.3 |                  30.2 |          12.1 |           3.4 |                          7.3 |

## Coverage by true-age band (%)

| method                                          |   <12 |   12-18 |   18-30 |   30+ |
|:------------------------------------------------|------:|--------:|--------:|------:|
| no fix                                          |  79.4 |    93   |    88.4 |  41.9 |
| output shift, average                           |  89.2 |    94.2 |    91.1 |  52.7 |
| output shift, 90/90                             |  92.3 |    95.7 |    93.3 |  57.2 |
| ComBat, no age term                             |  87.9 |    99.9 |    93.8 |  30.6 |
| ComBat, location                                |  89.8 |    94.4 |    95.4 |  50.6 |
| ComBat, location + scale                        |  88.3 |    93.6 |    93.9 |  54   |
| ComBat, location + output shift                 |  90.9 |    92.8 |    92.5 |  65.1 |
| ComBat, location + scale, true age (not usable) |  91.6 |    93.8 |    94.1 |  53   |

## Coverage per site (%)

| site     |   no fix |   output shift, average |   output shift, 90/90 |   ComBat, no age term |   ComBat, location |   ComBat, location + scale |   ComBat, location + output shift |   ComBat, location + scale, true age (not usable) |
|:---------|---------:|------------------------:|----------------------:|----------------------:|-------------------:|---------------------------:|----------------------------------:|--------------------------------------------------:|
| CALTECH  |       75 |                      71 |                    75 |                    61 |                 74 |                         72 |                                80 |                                                71 |
| KKI      |       83 |                      95 |                    96 |                    72 |                 91 |                         91 |                                95 |                                                90 |
| LEUVEN_1 |      100 |                     100 |                   100 |                    90 |                100 |                        100 |                               100 |                                               100 |
| LEUVEN_2 |       95 |                      94 |                    94 |                   100 |                 95 |                         95 |                                95 |                                                95 |
| MAX_MUN  |       59 |                      70 |                    73 |                    56 |                 80 |                         81 |                                75 |                                                80 |
| NYU      |       93 |                      95 |                    96 |                    99 |                 95 |                         93 |                                93 |                                                95 |
| OHSU     |       60 |                     100 |                   100 |                    70 |                 99 |                         97 |                                99 |                                                93 |
| OLIN     |       94 |                      93 |                    94 |                   100 |                 99 |                         94 |                                95 |                                                95 |
| PITT     |       92 |                      87 |                    92 |                    97 |                 99 |                        100 |                                98 |                                                99 |
| SBL      |      100 |                     100 |                   100 |                    11 |                 70 |                         80 |                               100 |                                                78 |
| SDSU     |      100 |                     100 |                   100 |                   100 |                100 |                        100 |                               100 |                                                99 |
| TRINITY  |       96 |                      95 |                    96 |                   100 |                 94 |                         90 |                                91 |                                                86 |
| UCLA_1   |       93 |                      89 |                    93 |                    96 |                 83 |                         82 |                                84 |                                                85 |
| UM_1     |       73 |                      88 |                    91 |                    98 |                 88 |                         87 |                                89 |                                                93 |
| UM_2     |       77 |                      77 |                    82 |                    99 |                 82 |                         85 |                                82 |                                                86 |
| USM      |       83 |                      81 |                    85 |                    93 |                 89 |                         86 |                                86 |                                                83 |
| YALE     |       68 |                      97 |                   100 |                    94 |                 95 |                         95 |                                96 |                                                94 |
