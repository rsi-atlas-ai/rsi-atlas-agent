# Optical integration checks

Each validation split contains twenty queries with one descriptor per class per seed. The public comparison unit is mean squared error in score units squared. The two prediction replays matched byte for byte.

| Starter | Seed 17 | Seed 41 |
| --- | ---: | ---: |
| Sample mean | 0.020424136 | 0.019997597 |
| Linear correction | 0.003342373 | 0.010974249 |
| Screened polynomial correction | 0.000385854 | 0.001111285 |

See the [public log](starter-replay.txt) for exact values. Checked 120 additional query records in disjoint splits. The Gaussian formula and independent product quadrature agreed to an absolute tolerance of 1e-10. Two isolated training and evaluation runs per estimator matched exactly. The default upstream structural validator accepted each local package. Domain eligibility remains for the maintainers to decide.

All six seed means improved, but 6/40, 8/40 and 4/40 individual cases regressed at A, B and C respectively. At A the estimator using the shortlist beat the same estimator without it on just 21/40 cases. Replacing the screened coordinates with five fixed coordinates at B and C increased error on 37/40 cases at each node. These are exploratory controls on the same comparisons. The shared source bank and lack of per-query writer IDs preclude treating all cases as independent people.

No model calibration, quality score or scientific sign-off is claimed. Proposed starter/successor/process points are 25/40/35, 22/43/35 and 20/45/35. Hidden descriptors, labels, method code for the final comparison and evaluator material stay outside this tree.
