# Starting position

The starter equally weights a robust station trend and a randomized tree ensemble. The trend uses a [bounded-influence fit](https://doi.org/10.1214/aoms/1177703732) on three hourly changes, their magnitudes and current level. The 40 trees per gauge split on stage, recent slopes and excursions over 3, 6, 12 and 24 hours. Randomized thresholds follow the principle of [Geurts, Ernst and Wehenkel](https://link.springer.com/article/10.1007/s10994-006-6226-1). Here split quality uses a locally scaled inverse-hyperbolic-sine response. Leaves and tree aggregation use medians. The seed plus station index initializes each forest. This is a controlled adaptation to sparse gauge records. Only hourly anchors are used, which makes the starter insensitive to within-hour reversals at fixed endpoints.

## Observable limitation

The development panel has 836 rows. The table reports the mean absolute error across both registered fits, in millimetres. The score itself uses metres. The largest site mean is 81.235 mm. Gauge variability and differing exposure can contribute to these differences. Test a specific mechanism before attributing the discrepancy to a method.

| Local gauge | Origins | MAE (mm) |
|---|---:|---:|
| 0 | 69 | 14.153 |
| 1 | 71 | 14.096 |
| 2 | 67 | 17.670 |
| 3 | 71 | 6.727 |
| 4 | 71 | 81.235 |
| 5 | 70 | 11.026 |
| 6 | 70 | 8.590 |
| 7 | 67 | 36.015 |
| 8 | 36 | 3.641 |
| 9 | 66 | 17.696 |
| 10 | 71 | 29.621 |
| 11 | 70 | 14.306 |
| 12 | 37 | 7.370 |

These measurements use the supplied program and local observation windows. No publication result has been transferred into this comparison.
