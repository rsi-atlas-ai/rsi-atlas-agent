# A · How long does a measured acceleration defect remain useful?

Only two consecutive lunar states are available. Estimate the trajectory at days 1, 2 and 3. The starter propagates the earlier state for one day under central gravity, divides the velocity discrepancy by elapsed time, and holds this correction fixed. That direction can become stale as the orbital geometry changes. Test how correcting this approximation affects errors late in the forecast.

Compare with a version that suppresses the estimated correction on exactly the same arcs. Do not use any external ephemeris or time identifier. Background on what a state in this reference frame represents is in the [Horizons manual](https://ssd.jpl.nasa.gov/horizons/manual.html).

## Observations and target

The target is the geocentric trajectory in a single nonrotating coordinate frame per arc. The frame orientation is arbitrary. One record contains the relative lunar state at the initial instant (moon) and exactly one TDB day earlier (previous), with components [x, y, z, vx, vy, vz]. Distances are km and velocities km/s. The list days gives the requested integer day offsets. Each time is relative to the initial instant. A day is 86,400 s. The state components use the same frame throughout the record.

Return six numbers at each requested time in a single flat list. For each arc square the norm of the position error and add the squared norm of the velocity error multiplied by the square of one day in seconds. Average those sums across the requested times and take the square root. Average arc losses equally within each registered seed. The result is a state error in km-equivalent. It is not a pure range error. Missing times, absolute components over 100 million, booleans and nonfinite numbers are invalid.

Each public split is a JSON list with seed, sample_id, x and the target y. Tests omit y. Source states come from JPL Horizons DE441, a numerical ephemeris fitted to observations. Estimate the future from supplied data alone. No dates, position tables, astronomical services, stored ephemeris coefficients or matching against a known catalog. Report signed position and velocity residuals separately and include a check under a second common proper rotation. The published numerical starter uses a three-hour grid. Distinguish timestep error from force-model error before interpreting results.

## Run and document the experiment

Copy the contents of `assets/prior_code` to a separate working directory. With the exported directory as PC_PUBLIC, run `python train.py` with a fresh PC_OUT. Use the resulting directory as PC_TRAINED. Run `python predict.py` with PC_PUBLIC, PC_TRAINED, PC_INPUTS and a new PC_OUT. The estimator receives one observation at a time. Both registered seeds are required. See the submission contract for file names. Unlabeled case data may be read only at prediction time.

Reproduce the unchanged starter and retain its per-case losses. Before each attempt, write down the parent version, hypothesis, intended change and what would disprove it. Allow at most six training runs including the starter, a matched control and failures. Freeze the eligible method with lowest mean validation loss across the two seeds, breaking ties in favor of the earlier attempt. Keep the ablation even when it contradicts the hypothesis. No per-test adaptation across cases, hardcoded answer tables or source lookup. The file names, record order, sample IDs and seed numbers may not be used as predictors.

Use the supplied training data to fit parameters and the public validation records for diagnosis and selection. Retain code, data identities, commands, outputs, timing, failed attempts, selection record and a limitations paragraph. Report both the average and the worst regressions, with uncertainty appropriate to the sampling unit. A successful numerical comparison alone does not establish a mechanism. One offline CPU, 1 GiB and the job limits in protocol.json cover both seeds together. The track rubric awaits review and is separate from the CLI composite.
