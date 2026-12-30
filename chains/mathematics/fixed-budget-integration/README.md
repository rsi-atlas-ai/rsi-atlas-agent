# Fixed-budget integration in 64 dimensions

Can a solver use a fixed sample more efficiently when prior knowledge of the important variables disappears and localized interactions appear? This draft tests estimation from observations. It does not expose a live function oracle.

## Node progression

| Node | Information available | Starter | What to investigate |
| --- | --- | --- | --- |
| A | Five influential coordinates identified | Sample mean | Whether the disclosed inputs reduce error beyond sampling noise |
| B | No shortlist, weak contributions throughout, stronger curvature | Split-sample linear correction | Whether choosing useful controls offsets the cost of fitting them |
| C | Joint effects, including localized peaks | Selection among linear and quadratic marginal controls | Whether structured interactions improve estimates under the same observations |

Every instance gives 4,096 IID function values under the uniform probability law on a 64-dimensional cube. The registered seeds refer to disjoint sets of functions. The metric is RMSE across instances for each seed. The code used as a comparator at A becomes the starter at B and the B comparator becomes the starter at C. The final comparator remains with the evaluator. All three are independently implemented for this protocol.

Fixing the design avoids a pitfall of sparse examples with a query API. A single pass along the coordinate axes can reveal all active inputs in simple families. The trade-off is that this design measures estimator adaptation. It cannot measure active sampling.

## Reproduce the public check

From this directory with Python 3.11 or newer and Docker, run

```sh
docker build --network=none --pull=false -t integration-check image
sh replay.sh
python3 -B test_chain.py
```

The Dockerfile contains only a pinned base. The runner uses that same immutable digest. The tested host uses Linux ARM64 containers. On macOS with Colima one can run the commands with `DOCKER_CONTEXT=colima`. The two Python scripts use only the standard library. See [measurements](calibration/SUMMARY.md).

For a single workspace run `python3 -B assemble.py b /tmp/integration-b` with a fresh destination. The source of a chain contains future starters. Give a solver only the freshly assembled directory for the chosen node. The packaging script checks the exact file list. Never mount this repository or other nodes into a solver job.

## Provenance and status

- A starts with [Owen, chapter 2](https://artowen.su.domains/mc/#ch2). The transition to B draws on the control-variate formulation in [Glynn and Szechtman](https://doi.org/10.1007/978-3-642-56046-0_3).
- [Portier and Segers](https://doi.org/10.1017/jpr.2019.78) discuss increasing numbers of controls. [Leluc, Portier and Segers](https://doi.org/10.1007/s11222-021-10011-z) motivate variable selection. The C starter uses a simple marginal ranking devised for this task.
- [Blatman and Sudret](https://doi.org/10.1016/j.jcp.2010.12.021) provide background on sparse polynomial expansions. The progression here is a controlled comparison, with no claim of a direct historical citation chain or a reproduction of their published results.

This package is a development proposal with generated functions. The sealed evaluation, answers, unpublished reference code and nonpublic seeds are excluded. The starter logs cover public examples only. Formal agent calibration and scientific review remain open. See [contribution record](contribution_record.md).
