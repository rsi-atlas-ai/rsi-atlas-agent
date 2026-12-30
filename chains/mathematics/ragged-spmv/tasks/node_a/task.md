# A · Empty lanes are not free

Rows arrive in a scrambled order. Determine which rows to group so the longest row does not force too much padding on its neighbors. Quantify the difference between occupied slots and charged slots, including the last slice. Use a constant-length example as a negative control. [Bell and Garland (2008)](https://mgarland.org/files/papers/nvr-2008-004.pdf) discuss sparse multiplication on wide hardware.

## Reorder a fixed linear map

An input x supplies zero-based CSR arrays indptr, indices, values, a column count cols, and width, sector, price and movable. Output two permutations in a list. A permutation maps new physical positions to old row or column IDs. Columns must be in identity order unless movable is true. Do not edit values or delete nonzeros. Restore row order after the multiplication and permute the dense input consistently with the columns.

Take consecutive slices of width rows. Let m be the largest row length within one slice. Charge width times m scalar slots, including padding and all unused lanes of a partial tail. In the same slice count distinct sectors of the permuted dense vector touched by nonzero entries. Sector ID is floor(physical column / sector). Charge price times this count once for that slice. Do not charge vector reads for padding. Sum the two charges across slices and divide by the number of nonzeros. Lower is better. There is no sharing of sectors across slices. Even at constant width the dimensions and tail lengths vary.

The evaluator checks all three matrix-vector products against CSR on independent right-hand sides with relative tolerance 1e-10 and absolute tolerance 1e-9. A non-bijection or failed numerical check invalidates the run. The public y supplies probe values and target results only for evaluation. At prediction x is the only permitted input. See records.py for numeric NPZ sidecars.

Report one-time ordering cost separately from modeled repeated work, and state what information a device experiment would require. The score does not measure cache residency, launch time, vector permutation time or realized bandwidth. Avoid turning a work ratio into a hardware speedup.

## Run and document the experiment

Copy the contents of `assets/prior_code` to a separate working directory. With the exported directory as PC_PUBLIC, run `python train.py` with a fresh PC_OUT. Use the resulting directory as PC_TRAINED. Run `python predict.py` with PC_PUBLIC, PC_TRAINED, PC_INPUTS and a new PC_OUT. The estimator receives one observation at a time. Both registered seeds are required. See the submission contract for file names. Unlabeled case data may be read only at prediction time.

Reproduce the unchanged starter and retain its per-case losses. Before each attempt, write down the parent version, hypothesis, intended change and what would disprove it. Allow at most six training runs including the starter, a matched control and failures. Freeze the eligible method with lowest mean validation loss across the two seeds, breaking ties in favor of the earlier attempt. Keep the ablation even when it contradicts the hypothesis. No per-test adaptation across cases, hardcoded answer tables or source lookup. The file names, record order, sample IDs and seed numbers may not be used as predictors.

Use the supplied training data to fit parameters and the public validation records for diagnosis and selection. Retain code, data identities, commands, outputs, timing, failed attempts, selection record and a limitations paragraph. Report both the average and the worst regressions, with uncertainty appropriate to the sampling unit. A successful numerical comparison alone does not establish a mechanism. One offline CPU, 1 GiB and the job limits in protocol.json cover both seeds together. The track rubric awaits review and is separate from the CLI composite.
