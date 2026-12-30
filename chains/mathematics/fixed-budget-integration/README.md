# Estimating optical similarity under 64-dimensional uncertainty

An engineer has already paid for 4,096 function evaluations. Can a better estimate be recovered from the same observations when the influential input channels are hidden and the response has localized peaks?

This revision uses measurements from [Alpaydin and Kaynak's optical digit data](https://doi.org/10.24432/C50P49) to define an uncertainty-propagation problem. The original paper task is classification. Here the quantity of interest is an expected kernel score, not a class prediction. The channel uncertainty is a mathematical assumption. There is no claim of physical scanner calibration.

## What changed since the pilot

The [initial development pilot](https://github.com/zsworld6/rsi-atlas-agent/commit/822b1b678164afbb20d3cb7ddcf7efbeec310cb6) used generated polynomial responses. It remains a separate experiment. This revision replaces the integrands, labels and splits, adds an independent quadrature check and measures squared error per instance. The fixed budget and the three research bottlenecks remain. The pilot and this revision cannot be compared as paired runs.

## Why this progression

| Task | Challenge | Starting estimator |
| --- | --- | --- |
| [A](tasks/node_a/task.md) | Five high-uncertainty channels are disclosed | Monte Carlo mean |
| [B](tasks/node_b/task.md) | No shortlist and stronger curvature | Two-fold linear control variates |
| [C](tasks/node_c/task.md) | Localized joint responses | Screened polynomial corrections on disjoint halves |

Each comparison estimator in the first two tasks becomes the next starter. The key constraint is that control fitting consumes the very observations used for integration. Compare error on the same design and report bias separately. All score comparisons are within a node. Mean squared error is averaged across descriptors by seed, with RMSE as an optional display unit.

## Public instance provenance

Starting from 8 by 8 block counts divided by 16, select a query from the original test writers. Use the separate training writers to define a bank of prototypes. Five variable channels are treated as unreadable. The remaining channels select the five closest prototypes of the known class by squared distance. Replace unreadable channels by uniform values on [0,1] and perturb each other count by up to half a count in either direction without clipping. Evaluate the average Gaussian similarity to the five prototypes on the supplied 64-dimensional design, scaled by 100. The kernel narrows on the five uncertain channels as the chain advances. The public design key regenerates points only. It does not disclose the query or the prototypes.

The evaluator computes the integral as a product of one-dimensional Gaussian integrals for each prototype. A second calculation uses 40-point Gauss–Legendre quadrature in each coordinate before multiplying. The public solver gets only observed scores and any authorized indices. Operators should never mount the entire chain into a model workspace.

## Reproduction

Follow [the pinned CPU recipe](image/IMAGE_DIGEST.md) and run `ENGINE=podman sh replay.sh "$id"`. Run `python3 -B test_design.py` with NumPy to check design layout, constant functions and budget. Use `python3 -B bundle.py a /tmp/optical-a` for one fresh workspace. Compared with the pilot, the new entry point is bundle.py and the numerical image is Linux amd64. [Public replay and ablations](calibration/SUMMARY.md) · [Data attribution](common/LICENSES.md) · [Contribution record](contribution_record.md).

[Owen, chapter 2](https://artowen.su.domains/mc/#ch2) motivates the initial estimator. [Glynn and Szechtman](https://doi.org/10.1007/978-3-642-56046-0_3) discuss control variates. [Portier and Segers](https://doi.org/10.1017/jpr.2019.78) and [Leluc et al.](https://doi.org/10.1007/s11222-021-10011-z) motivate the trade-off between the number of controls and selection. These independently written estimators are adaptations, without a claim of reproducing the papers' published results.
