# A trade-off between update count and gain

Mean public starter loss by seed. The [replay log](starter-replay.txt) contains 12 labeled validation cases per node.

| Stage | 17 | 41 |
| --- | ---: | ---: |
| Fixed pairs | 0.281490 | 0.199344 |
| Largest gradient gap | 0.005047 | 0.013996 |
| Largest clipped gain | 0.022703 | 0.011995 |

The three default structural validations passed. All starter and comparison runs matched on repeated training, prediction and scoring in separate offline jobs. Each node rejected 16 malformed payloads.

## Why the control matters

There were 24 additional problems per node. A and B improved in every pair. In C the comparison policy beat the starter on 18 of 24 under the common 88-unit limit. It executed an average of 18.25 updates against 12.67. Both can finish with credits left if the next step cannot be afforded.

Truncating the two schedules to the shorter executed prefix and eliminating the fee advantage changed the count to 3 of 24. Across cases, the mean reduction in normalized shortfall switched from positive to negative. The improvement under the stated budget therefore gives weak support for the claim that the strategy chooses better individual updates. It also does not establish a hardware throughput gain.

This is an exploratory numerical comparison with six class pairs. Official agent calibration and quality review remain open.
