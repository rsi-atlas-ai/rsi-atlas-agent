# Forecast the next three hours of river stage

Identify when the supplied short-history forecast misses a change of direction. Improve it without transferring errors to quieter gauges. Forecast the **signed change in metres**. If stage increases from 2.20 m to 2.23 m, the target is +0.03 m. This historical task concerns gauge height relative to each local datum. It provides no operational forecast or warning.

## Evidence you can use

89-day winter windows from January 1 at noon UTC in 2022 and 2023 for training and in 2024 for development. The evaluation spans four 89-day periods starting in April, July and October 2025 and January 2026. Training contains 17,316 rows and visible development contains 836 across 13 gauge codes. The two files are [train.csv](assets/data/train.csv) and [validation.csv](assets/data/validation.csv). All files authorized for this node appear in [allowlist.json](allowlist.json).

A CSV row starts with a local string identifier and an integer site code. The next 4 columns run from x0, the most recent height, to x3, 3 hours earlier, stepping backwards by 60 minutes. The final y column is the label. Queries omit y. The observations contain no missing values. Gauge codes may identify separate fitted relationships. Row identifiers, row order, neighbouring queries, external data, future measurements and other task materials are forbidden as features.

Read the [method card](assets/prior_history/method.md) and [attribution](LICENSES.md). The measured development MAE is 0.026151466 m, averaged over labels 319 and 733. Lower is better. The two runs share dates. They do not increase the number of independent observations.

## Run and improve the starter

From this directory, use the pinned Linux x86-64 image supplied by the operator. With Podman installed, run the following command. Supply a new output directory for each run.

```bash
python3 -B tools/smoke.py --out /tmp/river-a-smoke
```

The helper runs [train.py](assets/prior_code/train.py) and [predict.py](assets/prior_code/predict.py) in separate containers. It checks row order, finite values, both fits and agreement with the measured development scores to 10⁻⁹ m. The operator withholds development labels from the executable during fitting and scores the returned predictions separately.

Change the representation or estimator using only the supplied evidence and NumPy. Fit on training labels only. You may inspect development labels to diagnose errors and select a proposal. Do not train on them. Check both fits, report the largest errors by gauge and keep a matched ablation. Does a shared response leave systematic site errors? Check the site errors and explain any penalty for reducing cross-site sharing. Each job has 60 seconds in total across both fits, one CPU thread, 2048 MiB, no network and no accelerator. Stay below 100 output files and 64 MiB. The prediction JSON alone is limited to 4 MiB.

## Research record and final choice

Before each attempt, register a falsifiable hypothesis, its parent, the change and the evidence that motivated it. Use [round.json](round.json) and [snapshot.py](tools/snapshot.py) to preserve the source. An independent one-attempt control runs before the research session. The operator withholds its result until selection is frozen. It cannot enter the research history. You may make at most six registered attempts including ablations and failures. Choose the valid proposal with lowest mean development MAE across both labels. Earlier registration breaks ties. No hidden score may influence this decision.

Submit the selected training and prediction programs with any supporting code, README, report and complete evidence. Follow [submission_contract.json](submission_contract.json) for the interface, [protocol.json](protocol.json) for resource limits, and [rubric.json](rubric.json) for uncertainty, site protection and research credit. Explain adverse results. An independently verified method can earn 35 points for clearing the starter, 30 for approaching the sealed reference and 35 for a documented research process.
