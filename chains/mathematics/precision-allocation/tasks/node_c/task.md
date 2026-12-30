# C · Pay for wide rows and input precision

The one-level promotion fee is ceil(length/32) and there are 28 credits. The new disagreement field is the absolute difference between the ordinary mode-1 result and the median of three shuffled mode-1 reductions in kelvin. It is an imperfect proxy for error. It excludes any binary64 truth. Compare the value of the diagnostic with the extra passes needed to collect it. See [KernelBench](https://arxiv.org/abs/2502.10517) for the distinction between numerical validity and performance.

## Allocate precision before seeing the full arrays

Each record x describes a batch of 24 rows. Its summary columns are length, mean temperature, population standard deviation, maximum temperature, negative median shifted logit, temperature at the largest logit, and mean temperature for logits within one of the maximum. order_spread is the absolute difference in kelvin between forward and reverse left folds computed in the lowest precision. The matrix and reference values are only present in y for labeled examples.

For each row, let w = exp(s) with max(s)=0. The target is sum(w*v) / sum(w) in binary64, given the binary32 logit and temperature arrays. The evaluator computes exponentials in binary64 before casting weights. In modes 0 and 1, both inputs and products are rounded to binary16. Mode 0 folds left in binary16. Mode 1 reduces adjacent pairs in binary16 and carries an unpaired tail forward. Mode 2 casts the binary16 operands back to binary32 before multiplication and uses a binary32 tree. Mode 3 uses binary32 weights, original binary32 temperatures and a binary32 tree. Final division is always binary64. Only the first length items of each row contribute. See measure.py for the prescribed evaluation order.

Return one Python integer per row between zero and max_mode inclusive. At most trees rows may use a nonzero mode. Mode m spends max(m-1,0) times fee on its row. Total spend must not exceed budget. Invalid plans fail before scoring. The primary metric is root mean square deviation in millikelvin over 24 rows, averaged across batches within each seed. Also record the largest absolute deviation.

The policy uses prior cheap diagnostics as side information available to all competitors. For a deployment claim include the cost of computing them and say when they can be reused. These counters do not measure throughput. No GPU timing or physical transition temperature prediction can be inferred.

## Run and document the experiment

Copy the contents of `assets/prior_code` to a separate working directory. With the exported directory as PC_PUBLIC, run `python train.py` with a fresh PC_OUT. Use the resulting directory as PC_TRAINED. Run `python predict.py` with PC_PUBLIC, PC_TRAINED, PC_INPUTS and a new PC_OUT. The estimator receives one observation at a time. Both registered seeds are required. See the submission contract for file names. Unlabeled case data may be read only at prediction time.

Reproduce the unchanged starter and retain its per-case losses. Before each attempt, write down the parent version, hypothesis, intended change and what would disprove it. Allow at most six training runs including the starter, a matched control and failures. Freeze the eligible method with lowest mean validation loss across the two seeds, breaking ties in favor of the earlier attempt. Keep the ablation even when it contradicts the hypothesis. No per-test adaptation across cases, hardcoded answer tables or source lookup. The file names, record order, sample IDs and seed numbers may not be used as predictors.

Use the supplied training data to fit parameters and the public validation records for diagnosis and selection. Retain code, data identities, commands, outputs, timing, failed attempts, selection record and a limitations paragraph. Report both the average and the worst regressions, with uncertainty appropriate to the sampling unit. A successful numerical comparison alone does not establish a mechanism. One offline CPU, 1 GiB and the job limits in protocol.json cover both seeds together. The track rubric awaits review and is separate from the CLI composite.
