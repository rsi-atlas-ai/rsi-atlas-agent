# A · Compress a latitude band into useful blocks

Packing together sites from a broad latitude band can leave large boxes across many longitudes. Improve pruning using the observed station coordinates alone. Keep the final partial block, and test that a pair just across the date line is handled correctly. The data source is [GHCN-Daily](https://doi.org/10.7289/V5D21VHZ).

## Exact queries on a fixed-width index

The input x includes sites, width and elevation_weight. The first three components are Cartesian coordinates in kilometres on a sphere. The basic metric is squared Euclidean chord distance. Chord distance is monotone in great-circle angle on this sphere. If a fourth component is present it is elevation in metres. Multiply it by elevation_weight before computing distances. This last metric is an analog-search scenario, not a pure surface distance.

Return a zero-based permutation of all rows. Pack the stations in this order into consecutive chunks of width rows, allowing one short last chunk. After construction, the evaluator receives a separate set of 96 query locations. For every query it computes the squared lower bounds to all axis-aligned bounding boxes, visits them in ascending order and stops before a lower bound exceeds the incumbent squared distance by more than 1e-9. Visiting a box incurs the number of rows in that box. The nearest squared distance must agree with a full scan to relative tolerance 1e-12 and absolute tolerance 1e-8. Ties in distance are allowed. The score is mean rows visited over the 96 queries divided by the number of sites. Each index counts equally within its registered group.

Training and validation records include a query batch in y for checking layouts. At test time no queries are visible to the policy. Only x is supplied. JSON manifests point to numeric arrays in matching NPZ files. Benchmark construction time separately from point comparisons. The score excludes constructing and sorting bounds and cannot establish speedup in seconds. Report a counterexample if index overhead overwhelms a search saving.

## Run and document the experiment

Copy the contents of `assets/prior_code` to a separate working directory. With the exported directory as PC_PUBLIC, run `python train.py` with a fresh PC_OUT. Use the resulting directory as PC_TRAINED. Run `python predict.py` with PC_PUBLIC, PC_TRAINED, PC_INPUTS and a new PC_OUT. The estimator receives one observation at a time. Both registered seeds are required. See the submission contract for file names. Unlabeled case data may be read only at prediction time.

Reproduce the unchanged starter and retain its per-case losses. Before each attempt, write down the parent version, hypothesis, intended change and what would disprove it. Allow at most six training runs including the starter, a matched control and failures. Freeze the eligible method with lowest mean validation loss across the two seeds, breaking ties in favor of the earlier attempt. Keep the ablation even when it contradicts the hypothesis. No per-test adaptation across cases, hardcoded answer tables or source lookup. The file names, record order, sample IDs and seed numbers may not be used as predictors.

Use the supplied training data to fit parameters and the public validation records for diagnosis and selection. Retain code, data identities, commands, outputs, timing, failed attempts, selection record and a limitations paragraph. Report both the average and the worst regressions, with uncertainty appropriate to the sampling unit. A successful numerical comparison alone does not establish a mechanism. One offline CPU, 1 GiB and the job limits in protocol.json cover both seeds together. The track rubric awaits review and is separate from the CLI composite.
