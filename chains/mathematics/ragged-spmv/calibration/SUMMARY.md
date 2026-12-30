# Is an improvement stable under a change in sector pricing?

The public starter scores below are work units per actual nonzero, lower is better. Each seed has two validation slices of the same parent operator. The [replay log](starter-replay.txt) records both group means.

| Node | Seed 17 | Seed 41 |
| --- | ---: | ---: |
| A | 2.730854 | 2.794234 |
| B | 3.274939 | 2.995873 |
| C | 4.126710 | 3.269700 |

All 60 additional input blocks improved at their registered prices. At B every comparison used more padded slots. The average rose from 2,580 to 2,775.2 while mean vector-sector visits fell from 358.15 to 217.8. Repricing those exact layouts at 0.25 units per sector instead of 6 reversed the result in 18 of 20 cases. A layout can win because the cost model rewards one kind of locality more than another.

At C, holding the new row order fixed and restoring original columns increased sector counts in 20 of 20 cases. The modeled improvement excludes reordering the vector and the one-time setup cost. It should not be extrapolated to a specific processor.

Fifteen parent operators supply four confirmation blocks each. No parent overlaps the public or development sets. The default upstream validator accepted all three local structures. Isolated repeated training and evaluation matched exactly. Each evaluator rejected 16 malformed inputs. No formal agent calibrations or domain grades are included.
