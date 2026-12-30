# C · Allocate a common pool of factor entries

The graph radius remains two. You may now give up to five earlier positions to a row while the global budget remains 2n-3, exactly the maximum possible under the previous two-entry cap. Which rows deserve additional capacity, and what happens to the ones that lose it?

Show the complete distribution of row counts, whether the global budget binds and how much of the gain survives equalizing total spend. Include the incoming fixed-cap policy and a budget-matched alternative. If you discuss performance beyond the objective, report a fixed-iteration energy or residual control on identical right-hand sides. See [Templates, Chapter 3](https://www.netlib.org/templates/templates.pdf) for background on preconditioner costs.

## The optimization variable

A real symmetric positive definite block A arrives in a specified order, along with hops, cap and budget. Return n lists, one per row i, of distinct zero-based integers j strictly below i. Row zero must be empty. Every entry must be within the permitted graph distance in the undirected off-diagonal nonzero pattern. Use at most cap entries per row and budget in total. Diagonals are mandatory and implicit. You may score candidate patterns with public linear algebra. You may not permute the requested order or return numerical coefficients, timings or self-reported scores.

### Independent scoring

Let R be A normalized by the square roots of its diagonal on both sides. For a selected set J in row i define

    d_i = 1 - R[i,J] solve(R[J,J], R[J,i])

Use d_i = 1 for an empty row. The loss is (sum_i log d_i - log det R) / n with natural logarithms. A smaller value is better. The evaluator recomputes every pivot by Cholesky solves on the original entries and uses an independent full-block log determinant. Roundoff down to -1e-7 is clamped to zero. A nonpositive pivot or an illegal support invalidates the run. The score for a seed is the arithmetic mean across its blocks.

For intuition, in row i take a unit diagonal and pick the coefficients minimizing its quadratic form under R on the chosen support. Divide the resulting row by the square root of its pivot. The transformed block has unit diagonal, and its determinant equals det(R) divided by the product of pivots. The objective is therefore the log of the ratio of arithmetic to geometric mean eigenvalue of that transformed block. It measures spectral shape rather than solution time.

Public data are in train and validation files with JSON manifests and numeric NPZ sidecars. records.py loads them. x contains the matrix and restrictions. y provides the public scoring data only. Test inputs contain only x plus identity fields. See measure.py for exact validation. For each attempt report support construction cost, total off-diagonal nonzeros and per-block loss. Test at least one control that holds storage fixed. Make no claims about iteration counts without a separate convergence check.

## Run and document the experiment

Copy the contents of `assets/prior_code` to a separate working directory. With the exported directory as PC_PUBLIC, run `python train.py` with a fresh PC_OUT. Use the resulting directory as PC_TRAINED. Run `python predict.py` with PC_PUBLIC, PC_TRAINED, PC_INPUTS and a new PC_OUT. The estimator receives one observation at a time. Both registered seeds are required. See the submission contract for file names. Unlabeled case data may be read only at prediction time.

Reproduce the unchanged starter and retain its per-case losses. Before each attempt, write down the parent version, hypothesis, intended change and what would disprove it. Allow at most six training runs including the starter, a matched control and failures. Freeze the eligible method with lowest mean validation loss across the two seeds, breaking ties in favor of the earlier attempt. Keep the ablation even when it contradicts the hypothesis. No per-test adaptation across cases, hardcoded answer tables or source lookup. The file names, record order, sample IDs and seed numbers may not be used as predictors.

Use the supplied training data to fit parameters and the public validation records for diagnosis and selection. Retain code, data identities, commands, outputs, timing, failed attempts, selection record and a limitations paragraph. Report both the average and the worst regressions, with uncertainty appropriate to the sampling unit. A successful numerical comparison alone does not establish a mechanism. One offline CPU, 1 GiB and the job limits in protocol.json cover both seeds together. The track rubric awaits review and is separate from the CLI composite.
