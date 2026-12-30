# A precision budget is only part of the cost

Public starter RMSE in millikelvin, averaged over four batches in each group. See the [public replay log](starter-replay.txt).

| Node | Seed 17 | Seed 41 |
| --- | ---: | ---: |
| A | 48.494 | 34.991 |
| B | 21.219 | 20.194 |
| C | 14.536 | 15.383 |

The three default structural checks passed. Predictions and independently recomputed metrics matched across isolated replays. All 16 malformed input tests per node were rejected.

## What the pilot reveals

The additional comparison comprises 24 batches per node. A improved the batch average on 17 of 24. Suppressing the order-spread signal in the same selection policy cost only 0.026 mK on average. The policy with the signal beat that control in just 11 of 24 cases. A gain over a length heuristic cannot be fully credited to the pilot.

At B every batch improved when higher-precision accumulation became available. At C the comparator won 20 of 24. Turning off the shuffled-tree diagnostic in that comparator raised its mean RMSE from about 12.17 to 13.21 mK. The gain comes with extra work to collect the diagnostic. The models estimate row error, not launch latency or GPU throughput. No decision on real hardware efficiency can be made from these numbers.

There are six confirmation support pools per node and four disjoint query batches per pool. Rows within a pool share data. Reviewer scoring and model calibration are pending.
