# B · Does pre-filling missing values bias the reconstruction?

Keep the same shift-invariant Gaussian operator. A mask now removes isolated samples, dead columns and clusters of failed detectors. The current method fills rows by linear interpolation before applying the previous inverse. Decide whether this creates artificial structure in the recovered image. Quantify error on missing and retained detector positions separately, always against the original clean intensities.

Compare two versions differing only in treatment of missing samples. For background on separating fidelity and regularization, see [Getreuer (2012)](https://doi.org/10.5201/ipol.2012.g-tvd).

## Estimation protocol

Each patch is a 64 by 64 single-channel array. In x, observed contains measurements, valid is a Boolean mask, noise is the standard deviation of independent Gaussian read noise and sigma is the nominal blur radius in pixels. Clean values are in [0,1]. Add noise after blur, before masking. Observations can exceed that interval. Ignore masked entries. A masked zero is not a measurement.

The uniform blur convention is scipy.ndimage.gaussian_filter with mode wrap and truncate 4.0. Use the supplied additional calibration where present. The simulated sensor acts on a discrete periodic square, including its boundary. The primary metric covers every pixel of the clean image, including entries without observed data. For each patch compute 255 times root mean square intensity error. Average per patch within seed. Return exactly 4096 finite intensities in [0,1] in row-major order. Do not quantize them to byte values.

Each split has JSON records and a numeric NPZ sidecar. records.py resolves tensor names with pickle disabled. Public targets use y. Test inputs contain no y. Avoid fitting an image identity, retrieving stock images, comparing file names or using records jointly at test time. The solver receives real image content degraded under a specified simulation. It should not claim a camera-specific result.

Check the action on a constant field, describe how boundary values are handled and report how much output is clipped. In any method using a transpose, check a numerical inner-product identity. Compare errors on edges and smooth regions with an edge threshold fixed on training patches.

## Run and document the experiment

Copy the contents of `assets/prior_code` to a separate working directory. With the exported directory as PC_PUBLIC, run `python train.py` with a fresh PC_OUT. Use the resulting directory as PC_TRAINED. Run `python predict.py` with PC_PUBLIC, PC_TRAINED, PC_INPUTS and a new PC_OUT. The estimator receives one observation at a time. Both registered seeds are required. See the submission contract for file names. Unlabeled case data may be read only at prediction time.

Reproduce the unchanged starter and retain its per-case losses. Before each attempt, write down the parent version, hypothesis, intended change and what would disprove it. Allow at most six training runs including the starter, a matched control and failures. Freeze the eligible method with lowest mean validation loss across the two seeds, breaking ties in favor of the earlier attempt. Keep the ablation even when it contradicts the hypothesis. No per-test adaptation across cases, hardcoded answer tables or source lookup. The file names, record order, sample IDs and seed numbers may not be used as predictors.

Use the supplied training data to fit parameters and the public validation records for diagnosis and selection. Retain code, data identities, commands, outputs, timing, failed attempts, selection record and a limitations paragraph. Report both the average and the worst regressions, with uncertainty appropriate to the sampling unit. A successful numerical comparison alone does not establish a mechanism. One offline CPU, 1 GiB and the job limits in protocol.json cover both seeds together. The track rubric awaits review and is separate from the CLI composite.
