# A working set is a resource allocation decision

In the signed dual of a soft-margin SVM, two coefficients can change while their sum stays zero. The choice of those two indices is the research variable. Each solver emits a schedule. An independent evaluator replays the exact line maximizations and checks the final point against a feasible primal upper bound. No solver-supplied objective is accepted.

| Node | Constraint | Incoming rule | Diagnostic |
| --- | --- | --- | --- |
| [A](tasks/node_a/task.md) | 16 pair updates | Cycle through opposite classes | Are the chosen points still informative? |
| [B](tasks/node_b/task.md) | 24 updates, unequal penalties and variable curvature | Largest feasible gradient difference | How often is the step clipped? |
| [C](tasks/node_c/task.md) | 88 charge units, four cached rows | Maximum one-step gain | Does the preferred policy survive an equal-update control? |

The first two comparison methods become the next starters. The score is a relative dual shortfall against a certified feasible primal. It measures the optimization path, not classifier accuracy. The last stage simulates row fetches. Index selection is planned offline. Planning time and measured device time must be reported separately from this work model.

## Data and reproduction

[UCI Letter Recognition](common/LICENSES.md) blocks use 16 examples from each of two letters. The radial component is exp(−squared distance/18). Nodes B and C use 0.55 times that component plus 0.45 times (1 + dot product/16) squared. Each block has a diagonal ridge of 0.0001. Raw indices do not cross splits. Repeated feature values are possible. Group resampling by class pair accounts for some dependence.

See [the image recipe](image/IMAGE_DIGEST.md). From this directory use `ENGINE=podman sh replay.sh "$id"` after building the pinned image. Run `python3 -B test_dual.py` with NumPy to check a single exact line step, the cache and invalid schedules. Export one workspace with `python3 -B bundle.py a /tmp/margin-a`. Never show the entire repository to a solver.

[Chang and Lin](https://www.csie.ntu.edu.tw/~cjlin/papers/libsvm.pdf) describe the SVM formulation. [Fan, Chen and Lin (2005)](https://www.csie.ntu.edu.tw/~cjlin/papers/quadworkset.pdf) motivate testing curvature in working-set decisions. The specific cost model and comparisons here are new experimental choices. [Results](calibration/SUMMARY.md) · [Contribution record](contribution_record.md).
