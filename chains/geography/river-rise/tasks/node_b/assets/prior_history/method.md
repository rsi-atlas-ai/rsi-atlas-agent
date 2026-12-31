# Starting position

The program averages a pooled three-increment forecast and a per-gauge robust trend. The latter uses recent changes, their magnitudes and the current level. It standardizes within gauge, adds an intercept and performs eight rounds of reweighted penalized fitting. Large residuals receive weights proportional to their inverse magnitude past 4 mm. The local penalty is 5. [Huber](https://doi.org/10.1214/aoms/1177703732) motivates bounded influence. [Montero-Manso and Hyndman](https://arxiv.org/abs/2008.00444) describe the distinction between shared and local fits. The fixed average is a local design choice. It still sees only the most recent three hours.

## Observable limitation

The development panel has 836 rows. The table reports the mean absolute error across both registered fits, in millimetres. The score itself uses metres. The largest site mean is 85.328 mm. Gauge variability and differing exposure can contribute to these differences. Test a specific mechanism before attributing the discrepancy to a method.

| Local gauge | Origins | MAE (mm) |
|---|---:|---:|
| 0 | 69 | 15.702 |
| 1 | 71 | 15.344 |
| 2 | 67 | 16.921 |
| 3 | 71 | 7.821 |
| 4 | 71 | 85.328 |
| 5 | 70 | 16.656 |
| 6 | 70 | 8.483 |
| 7 | 67 | 36.200 |
| 8 | 36 | 5.714 |
| 9 | 66 | 23.595 |
| 10 | 71 | 30.288 |
| 11 | 70 | 14.692 |
| 12 | 37 | 5.928 |

These measurements use the supplied program and local observation windows. No publication result has been transferred into this comparison.
