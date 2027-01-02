# Starting position

The program learns one least-squares response to the last three hourly increments and applies it at every site, with no intercept. It fits the signed three-hour change directly. [Hyndman and Athanasopoulos, chapter 9](https://otexts.com/fpp3/arima.html) explain the idea of using lagged observations. A shared linear response can fit a changing river poorly even when it works at a quieter site. Test the residual patterns by site and by recent movement.

## Observable limitation

The development panel has 836 rows. The table reports the mean absolute error across both registered fits, in millimetres. The score itself uses metres. The largest site mean is 91.004 mm. Gauge variability and differing exposure can contribute to these differences. Test a specific mechanism before attributing the discrepancy to a method.

| Local gauge | Origins | MAE (mm) |
|---|---:|---:|
| 0 | 69 | 17.701 |
| 1 | 71 | 16.366 |
| 2 | 67 | 20.015 |
| 3 | 71 | 9.110 |
| 4 | 71 | 91.004 |
| 5 | 70 | 25.606 |
| 6 | 70 | 8.176 |
| 7 | 67 | 34.325 |
| 8 | 36 | 8.506 |
| 9 | 66 | 31.541 |
| 10 | 71 | 37.097 |
| 11 | 70 | 15.832 |
| 12 | 37 | 6.368 |

These measurements use the supplied program and local observation windows. No publication result has been transferred into this comparison.
