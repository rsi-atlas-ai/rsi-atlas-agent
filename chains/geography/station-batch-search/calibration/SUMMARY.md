# How many point distances were actually evaluated?

Public starter measurements are fractions of a full scan. Ten public validation indexes per node, with 96 queries each. See the [run log](starter-replay.txt).

| Starter | 17 | 41 |
| --- | ---: | ---: |
| Coarse strips | 0.216494 | 0.217432 |
| Latitude ordering | 0.085583 | 0.081751 |
| Horizontal subdivision | 0.066386 | 0.066997 |

On 60 additional indexes, the mean scan fraction improved on 58. All distances agreed with exhaustive search for both layouts. We independently counted the occupants of all boxes whose lower bound did not exceed the exhaustive minimum plus tolerance. The counts matched the comparison traversal for every query.

At C, the per-index mean improved from 6.26% to 5.77% of the sites examined. The average within-index 95th percentile changed only from 11.44% to 11.40%. About 9.7% of the individual queries at C needed more point checks, although only two of twenty indexes regressed in aggregate. The shuffled station groups need not be statistically independent. Do not equate this comparison-count reduction with wall-clock acceleration.

All three structural checks passed with the default validator. Repeated isolated training and evaluation reproduced exactly. Sixteen malformed inputs per node were rejected. No official calibration or quality score is claimed.
