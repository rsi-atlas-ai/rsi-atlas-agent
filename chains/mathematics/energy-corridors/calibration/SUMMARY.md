# Feasibility and the worst-case objective

Mean public starter loss by seed. The [replay log](starter-replay.txt) covers eight validation episodes at each node.

| Stage | 17 | 41 |
| --- | ---: | ---: |
| Adjacent trades | 0.883320 | 0.901722 |
| Uniform contraction | 0.893488 | 0.895847 |
| Mean profile | 0.975506 | 0.985561 |

Default structural checks passed on all three nodes. Repeated isolated training and evaluation reproduced exactly. Sixteen malformed inputs were rejected at each node. A zero action was checked separately.

## Check the value, then the interpretation

On each of 144 additional episodes, the comparator improved the primary score. For an independent numerical check let F be the greatest of the daily costs. At the proposed solution form an affine lower bound for each day's convex function, then minimize the maximum of those planes over the same feasible set by linear programming. This gives a numerical lower bound on the best possible F. The largest observed difference from that bound was below 1.3e-6.

At C, the mean-profile starter lost to a zero action on 15 of 48 episodes. The comparison method never lost to idle on this measure. However, the highest instantaneous grid draw increased relative to the starter in 28 episodes. A lower quadratic cost does not certify a reduction in peak power.

One residence and twelve confirmation months cannot establish generalization across households. These figures are for numerical methods. No agent or reviewer result is claimed.
