# B · A large gradient difference need not buy a large step

Different directions can now have very different curvature and available slack. Find which part of the predicted gain becomes unreliable when the maximizer hits a bound. Hold the number of replayed steps fixed. [Fan, Chen and Lin (2005)](https://www.csie.ntu.edu.tw/~cjlin/papers/quadworkset.pdf) discuss curvature in working-set selection.

## Signed dual

An input x supplies the Gram matrix K, labels y in {-1,1}, positive penalties C, an integer budget and cache_rows. Your only decision is the ordered list of directed coordinate pairs. Starting from a zero vector b, the grader maximizes

    D(b) = yᵀb − bᵀKb / 2

subject to sum(b)=0 and min(0,C_i y_i) ≤ b_i ≤ max(0,C_i y_i). For a pair (i,j), increase b_i and decrease b_j by the same nonnegative amount. The grader clips (g_i−g_j)/(K_ii+K_jj−2K_ij), with g=y−Kb, at zero and the two available slacks. It recomputes the gradient directly. An unproductive step still costs work.

Return exactly budget valid directed pairs. Each index must be an integer within range and the two indices must differ. All slots are validated. With cache_rows zero, each step costs one unit. Otherwise the cache starts empty and a step costs one plus three per absent row, determined before updating the cache. Put i then j at the front of the cache, preserving the previous order for other retained rows. Stop before the first unaffordable step. Complete any unused tail with valid pairs. No data are carried between cases. Planning may inspect the entire matrix offline. The budget measures execution of the proposed tape, not the cost of selecting it.

The score per case is 1 − D_final/U. U is an independently measured positive feasible primal upper bound. We verify the primal-dual gap of that bound to within 1e-5 times max(1,U) before freezing a case. Public records carry U in y for checks. Test predictions have no bound. Input JSON and numeric NPZ sidecars are loaded by records.py.

Report the signed-box feasibility residual, final dual value, number of executed steps and per-case planning time. Credit the cache model only if an equal-update control supports the claim.

## Run and document the experiment

Copy the contents of `assets/prior_code` to a separate working directory. With the exported directory as PC_PUBLIC, run `python train.py` with a fresh PC_OUT. Use the resulting directory as PC_TRAINED. Run `python predict.py` with PC_PUBLIC, PC_TRAINED, PC_INPUTS and a new PC_OUT. The estimator receives one observation at a time. Both registered seeds are required. See the submission contract for file names. Unlabeled case data may be read only at prediction time.

Reproduce the unchanged starter and retain its per-case losses. Before each attempt, write down the parent version, hypothesis, intended change and what would disprove it. Allow at most six training runs including the starter, a matched control and failures. Freeze the eligible method with lowest mean validation loss across the two seeds, breaking ties in favor of the earlier attempt. Keep the ablation even when it contradicts the hypothesis. No per-test adaptation across cases, hardcoded answer tables or source lookup. The file names, record order, sample IDs and seed numbers may not be used as predictors.

Use the supplied training data to fit parameters and the public validation records for diagnosis and selection. Retain code, data identities, commands, outputs, timing, failed attempts, selection record and a limitations paragraph. Report both the average and the worst regressions, with uncertainty appropriate to the sampling unit. A successful numerical comparison alone does not establish a mechanism. One offline CPU, 1 GiB and the job limits in protocol.json cover both seeds together. The track rubric awaits review and is separate from the CLI composite.
