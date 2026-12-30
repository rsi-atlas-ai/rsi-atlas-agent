# C · Transfer evidence across San Francisco Bay

A 168-hour gap removes a week of the target record. A new field, neighbor, is a complete simultaneous 912-hour series from San Francisco station 9414290. Its local mean sea level, phase and amplification differ from Alameda. Do not treat the stations as interchangeable or use one vertical datum as an absolute national reference.

Use a matched control that excludes the neighbor. Separately test a deliberately misaligned neighbor to see whether gains depend on coincidence in time. Quantify the effect on extreme heights and on ordinary hours. Source metadata are available for [San Francisco](https://tidesandcurrents.noaa.gov/stationhome.html?id=9414290).

## Retrospective reconstruction

An observation is a 912-hour window at the Alameda tide gauge. Its fields are hours, offset, width and levels. The target interval is the half-open range [offset, offset + width), indexed from zero. The levels vector in metres contains all hours before the gap followed by all hours after it. Use both sides. These are elapsed GMT hours with no daylight-saving discontinuities. The station datum is local mean sea level.

Each record in train.json and validation.json contains seed, sample_id, x and the measured y. records.py loads numeric arrays by key from the accompanying NPZ files. At prediction, y is absent. Restore the omitted segment in chronological order without changing its length. Predictions are in metres, not millimetres. Reject nonfinite or implausible magnitudes over 50 m. The per-outage score is RMSE multiplied by 1,000 to convert to mm. Give each outage equal weight within a seed.

Report the largest absolute error over the gap, the signed error at the observed maximum and whether peaks shift in time. Keep these diagnostics separate from the primary loss. Every scored target has both supplied NOAA flags clear. Other observations retain the archival values, including occasional flagged context. This is retrospective gap recovery, not real-time forecasting.

Use no calendar lookup, stored answers or online tide tables. Known frequencies are admissible with citations. Explain how your chosen components can be identified in a 38-day record. Preserve a same-window control for each additional evidence source or correction.

## Run and document the experiment

Copy the contents of `assets/prior_code` to a separate working directory. With the exported directory as PC_PUBLIC, run `python train.py` with a fresh PC_OUT. Use the resulting directory as PC_TRAINED. Run `python predict.py` with PC_PUBLIC, PC_TRAINED, PC_INPUTS and a new PC_OUT. The estimator receives one observation at a time. Both registered seeds are required. See the submission contract for file names. Unlabeled case data may be read only at prediction time.

Reproduce the unchanged starter and retain its per-case losses. Before each attempt, write down the parent version, hypothesis, intended change and what would disprove it. Allow at most six training runs including the starter, a matched control and failures. Freeze the eligible method with lowest mean validation loss across the two seeds, breaking ties in favor of the earlier attempt. Keep the ablation even when it contradicts the hypothesis. No per-test adaptation across cases, hardcoded answer tables or source lookup. The file names, record order, sample IDs and seed numbers may not be used as predictors.

Use the supplied training data to fit parameters and the public validation records for diagnosis and selection. Retain code, data identities, commands, outputs, timing, failed attempts, selection record and a limitations paragraph. Report both the average and the worst regressions, with uncertainty appropriate to the sampling unit. A successful numerical comparison alone does not establish a mechanism. One offline CPU, 1 GiB and the job limits in protocol.json cover both seeds together. The track rubric awaits review and is separate from the CLI composite.
