# Local checks for missing hourly heights

Public validation results in mm, lower is better. Each row covers six different gaps. The two seed groups contain different years.

| Duration | Seed 17 | Seed 41 |
| --- | ---: | ---: |
| 12 h | 256.853 | 249.425 |
| 72 h | 164.622 | 160.008 |
| 168 h | 83.149 | 98.518 |

The [raw log](starter-replay.txt) includes two identical prediction runs per validation split. All three default structural validations passed. In a separate comparison, each program was trained and replayed twice, under identical offline CPU limits. Both numerical outputs and independently recomputed metrics matched across replays. The evaluator rejected 16 malformed inputs per node.

## A higher mean gain can hide a regression

On six development windows, connecting the two immediate residuals at the gap boundaries after expanding the basis increased mean error by about 15 mm relative to the original two-frequency method. This motivated averaging a full tidal day. The final workspaces were frozen before the comparison on 54 additional gaps.

- At 12 h the comparator improved the two seed averages but worsened 5 of 18 individual gaps. Omitting its boundary adjustment reduced the regression in four of those five cases, restoring just one to better than the starter.
- At 72 h the larger basis with the previous bridge was within 1 mm of the new method in mean error and slightly better. The result gives no support for crediting the gain to the shorter bridge alone.
- At 168 h a continuity check shifted the neighboring series cyclically by 120 hours. It raised error in every one of the 18 cases. This is a timing sensitivity check. The shift can also introduce a seam, so it cannot identify a causal meteorological mechanism.

These controls are exploratory. Each confirmation year contributes three windows per node. Inference should resample whole years, with only six such blocks. No official quality rating or agent calibration sessions are reported. Starter, successor and process weights of 25/40/35, 22/43/35 and 20/45/35 are proposed for review.
