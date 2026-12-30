# B · A smaller store changes the active set

The usable storage range is narrow. A uniform contraction returns a feasible plan even when one brief excursion is the only issue. Identify where the storage level hits the boundary. Compare correcting the whole vector with a method that treats the cumulative bounds individually. See [Dynamic Energy Management](https://web.stanford.edu/~boyd/papers/pdf/dyn_ener_man.pdf) on coupling decisions across time.

## One feasible trajectory for each record

The load matrix L has 24 columns. Its rows are alternative complete days. Return exactly one vector u of 24 entries. One step is one hour. The storage level starts at energy/2, accumulates u and must stay in [0,energy] at every step. End at the starting level. The magnitude of every u is bounded by rate. Positive u charges the store. Export is allowed symmetrically and losses are omitted. Violations larger than 1e-7 invalidate the answer without any correction by the scorer.

For each row l of L, score

    F_l(u) = (sum_t (l_t + u_t)^2 + wear * sum_t u_t^2) / sum_t l_t^2.

The loss is the largest scenario value. Each episode carries equal weight in its seed. A zero action always scores one. Lower is better. This is smoothing in a normalized quadratic metric and can differ from reducing the single largest grid draw. Report both quantities and record whether any feasible action makes the objective worse than doing nothing.

The x object contains load, rate, energy and wear. Public files provide the input to the independent feasibility and objective check as y. Test queries supply only x. No forecasting is involved. Each record is optimized separately. The trade-off is between solving to a tighter tolerance and transferring a single feasible action across scenarios. A convincing solution includes a lower bound or first-order residual in addition to the loss.

## Run and document the experiment

Copy the contents of `assets/prior_code` to a separate working directory. With the exported directory as PC_PUBLIC, run `python train.py` with a fresh PC_OUT. Use the resulting directory as PC_TRAINED. Run `python predict.py` with PC_PUBLIC, PC_TRAINED, PC_INPUTS and a new PC_OUT. The estimator receives one observation at a time. Both registered seeds are required. See the submission contract for file names. Unlabeled case data may be read only at prediction time.

Reproduce the unchanged starter and retain its per-case losses. Before each attempt, write down the parent version, hypothesis, intended change and what would disprove it. Allow at most six training runs including the starter, a matched control and failures. Freeze the eligible method with lowest mean validation loss across the two seeds, breaking ties in favor of the earlier attempt. Keep the ablation even when it contradicts the hypothesis. No per-test adaptation across cases, hardcoded answer tables or source lookup. The file names, record order, sample IDs and seed numbers may not be used as predictors.

Use the supplied training data to fit parameters and the public validation records for diagnosis and selection. Retain code, data identities, commands, outputs, timing, failed attempts, selection record and a limitations paragraph. Report both the average and the worst regressions, with uncertainty appropriate to the sampling unit. A successful numerical comparison alone does not establish a mechanism. One offline CPU, 1 GiB and the job limits in protocol.json cover both seeds together. The track rubric awaits review and is separate from the CLI composite.
