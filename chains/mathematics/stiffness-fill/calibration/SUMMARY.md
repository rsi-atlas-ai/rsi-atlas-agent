# Pattern quality and actual solver behavior

Each starter was replayed twice on the public split. Values are mean log Kaporin measures. Lower is better. Each seed covers two validation blocks from the same parent.

| Node | Seed 17 | Seed 41 |
| --- | ---: | ---: |
| A | 0.048646 | 0.033606 |
| B | 0.256408 | 0.231572 |
| C | 0.139368 | 0.142159 |

[Public log](starter-replay.txt). All three packages passed the default structural checks. Separate training, prediction and evaluation runs reproduced exactly for both methods. Sixteen malformed payloads per node were rejected. A separate dense-factor calculation agreed with the evaluator to within 1e-10 on all 60 additional blocks.

## Equal cap versus equal spend

All 60 pairs improved on the primary objective. At B, restricting the new selector to direct edges matched the starter's actual spend and retained about 76% of its aggregate gain. At C, enforcing the starter's actual spend on each block retained about 92% of the gain. Normalizing by the cap alone would hide some of the cost difference.

## Does improvement transfer?

On each scaled block R we used four independent standard normal reference displacements u and set b = R u. Starting from zero, we ran ten preconditioned CG iterations with the fitted factor G and inverse preconditioner GᵀG. We measured the energy norm of the error relative to that of u and averaged the four values within a block. This is a downstream diagnostic on the same confirmation cases.

- A and B each improved the average but **three blocks out of twenty** in each node had higher energy error. At C no such regression occurred.
- Those counts stayed the same in the equal-spend controls. A lower log metric is insufficient evidence of an improvement for every load.
- There are only five parent matrices per node. These are exploratory checks of local approximations, without wall-clock speedup claims.

The proposed starter, successor and process weights are 25/40/35 at A and 20/45/35 at B and C. Domain review and actual model calibration have not been performed.
