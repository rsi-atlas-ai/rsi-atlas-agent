# When a good average day is a poor storage policy

Consider 24 hourly decisions with a fixed starting charge and a required return to that charge. If the battery is large, the best schedule can move power through the whole day. A narrow energy range couples decisions through cumulative constraints. A shared four-day commitment adds a different limitation. Optimizing the average profile can increase the worst daily cost.

| Node | New challenge | Starter |
| --- | --- | --- |
| [A](tasks/node_a/task.md) | Daily balance with a power cap | Independent trades between adjacent hours |
| [B](tasks/node_b/task.md) | The energy reservoir can hit its boundaries | Clipped load balancing and uniform contraction |
| [C](tasks/node_c/task.md) | One commitment for four complete days | Solve the mean-profile constrained quadratic problem |

The outcome is the maximum daily quadratic grid cost, including battery wear, divided within each day by that day's idle cost. The score therefore differs from the maximum instantaneous draw. The evaluator checks every prefix, every power level and the final balance before scoring. The B and C starters are the preceding comparisons.

## Reproduction and data

We aggregate the [UCI household power records](common/LICENSES.md) to complete hours and use separate months for public and internal experiments. Day labels and dates are withheld. The example is retrospective and assumes a lossless store and symmetric export. It does not evaluate real utility tariffs or household savings.

Build the [shared image](image/IMAGE_DIGEST.md) and run `ENGINE=podman sh replay.sh "$id"`. Run `python3 -B test_storage.py` with NumPy and SciPy to check conservation, rate, cumulative limits and worst-case selection. For a fresh isolated workspace use `python3 -B bundle.py a /tmp/storage-a` and give the solver only the export.

[Convex Optimization](https://web.stanford.edu/~boyd/cvxbook/bv_cvxbook.pdf) gives the optimality and supporting-hyperplane arguments. [Dynamic Energy Management](https://web.stanford.edu/~boyd/papers/pdf/dyn_ener_man.pdf) motivates intertemporal constraints. See the [local controls](calibration/SUMMARY.md) and [contribution record](contribution_record.md).
