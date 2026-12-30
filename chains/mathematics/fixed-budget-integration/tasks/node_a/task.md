# A · Which disclosed channels carry estimation error?

The broad similarity response varies smoothly. known supplies five zero-based indices for the most uncertain measurements. Low-amplitude changes on all other channels remain present. Explore how the shortlist changes error relative to the plain average. Test the estimator with the same points and a blinded shortlist. See [Owen, Chapter 2](https://artowen.su.domains/mc/#ch2) for the basic sampling model.

## Task and measurement

Estimate the expectation of the observed function under the uniform probability law on the 64-dimensional cube [-1,1]^64. A constant function has its own value as the expectation. Do not multiply by the volume of the cube. Return a single scalar in response units. Nonfinite values, booleans and magnitudes above 100 million are invalid. The loss is the squared estimation error, averaged over cases separately by seed. You may also report its square root in the original response units.

Each function is an optical similarity score under a controlled model of measurement uncertainty. One nominal query and five same-class prototypes come from a real optical descriptor dataset. At a given perturbation the response is 100 times the average of five Gaussian similarities. Each similarity is the exponential of minus one half of a sum of squared, bandwidth-normalized differences. Each input coordinate changes its associated query channel affinely. There are five high-uncertainty channels and small independent perturbations elsewhere. The underlying descriptor, prototype values and class are unavailable. This is integration from a finite design. Do not look up the original data or identify a source record.

Each x contains design_key, values and known. Call columns(design_key) in solver.py to reconstruct the 64 vectors of 4096 coordinates in the correct order. The i-th function value corresponds to the i-th entry of each vector. Public train and validation files include y. Read their arrays with records.py. Every method receives these same 4096 observations in each case. No extra function evaluations are allowed. A surrogate may be evaluated with its own computation budget. Do not share cases during prediction.

Report signed residuals and the largest regression, along with a paired comparison. If a surrogate or control is learned from the observed values, separate fitting and evaluation folds or quantify any resulting bias. Verify its mean by a method independent of the fit.

## Run and document the experiment

Copy the contents of `assets/prior_code` to a separate working directory. With the exported directory as PC_PUBLIC, run `python train.py` with a fresh PC_OUT. Use the resulting directory as PC_TRAINED. Run `python predict.py` with PC_PUBLIC, PC_TRAINED, PC_INPUTS and a new PC_OUT. The estimator receives one observation at a time. Both registered seeds are required. See the submission contract for file names. Unlabeled case data may be read only at prediction time.

Reproduce the unchanged starter and retain its per-case losses. Before each attempt, write down the parent version, hypothesis, intended change and what would disprove it. Allow at most six training runs including the starter, a matched control and failures. Freeze the eligible method with lowest mean validation loss across the two seeds, breaking ties in favor of the earlier attempt. Keep the ablation even when it contradicts the hypothesis. No per-test adaptation across cases, hardcoded answer tables or source lookup. The file names, record order, sample IDs and seed numbers may not be used as predictors.

Use the supplied training data to fit parameters and the public validation records for diagnosis and selection. Retain code, data identities, commands, outputs, timing, failed attempts, selection record and a limitations paragraph. Report both the average and the worst regressions, with uncertainty appropriate to the sampling unit. A successful numerical comparison alone does not establish a mechanism. One offline CPU, 1 GiB and the job limits in protocol.json cover both seeds together. The track rubric awaits review and is separate from the CLI composite.
