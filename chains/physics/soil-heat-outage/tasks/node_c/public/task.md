# Can a distant boundary help when the nearby probe is missing?

The 20 cm instrument is offline for one week. You have a shallow probe at 5 cm and a deeper one at 50 cm. Is the deeper signal useful once the response to shallow forcing has been calibrated? A change in model flexibility can masquerade as a gain from that instrument. Isolate these effects on the same weather episodes and check whether the average result describes a typical station.

## Observations

Each episode starts with 168 hours of simultaneous measurements. The 20 cm probe then stops. Use the full traces from the working probes, including the requested day. The problem is retrospective. There are no observations at 20 cm after index 167.

| Field | Depth | Zero-based indices, inclusive |
|---|---|---|
| `history` | 20 cm | 0–167 |
| `upper` | 5 cm | 0–335 |
| `lower` | 50 cm | 0–335 |
| **Predict** | **20 cm** | **312–335** |

The source is Palecki et al. (2013), [USCRN Products](https://doi.org/10.7289/V5H13007), NOAA NCEI, Hourly02, 2023 subset accessed 2027-01-01. [Bell et al. (2013)](https://doi.org/10.1175/JHM-D-12-0146.1) describes the network's soil observations. The supplied numbers are observations in °C. The outages are imposed for evaluation. Sensor error and site variation remain. These derived exercises carry no NOAA endorsement.

At a given station in a given year, each episode occupies a distinct 15-day slot. Different stations may share calendar dates. Entry zero is the mean for the UTC hour ending at 01:00 on 1 January plus 48 + 360 × slot hours. Each selected slot has a continuous fortnight of usable measurements. No value was interpolated. The supplied maps associate visible samples with their station and source file hashes. Use them for audit and station weighting only. The reserved stations have no overlap with either visible split. Complete-case selection can underrepresent difficult instrumentation and weather regimes.

## Starting point

Horton, Wierenga & Nielsen (1983), [apparent thermal diffusivity](https://doi.org/10.2136/sssaj1983.03615995004700010005x), compares harmonic and numerical estimates. [Pickler et al. (2018)](https://doi.org/10.5194/cp-14-559-2018), equations 4–5, gives the transient response used here. [Hermoso de Mendoza et al. (2020)](https://doi.org/10.5194/gmd-13-1663-2020), section 2, studies how the choice of lower boundary changes a heat-transfer model. Here the lower sensor is a measurement with its own errors. This experiment does not reproduce the land-model study.

The starter uses 5 cm forcing and the pre-outage 20 cm record. It selects a response time from within-week variation, then fits a station-weighted ridge adjustment to residuals and forcing changes. It ignores the lower trace during fitting and prediction. A direct comparison against this starter cannot identify the effect of observing the 50 cm trace. The 10 cm record is excluded for every split, including training. Earlier versions and other tasks are outside the allowed input set.

## Mechanism test on validation

Compare **three** predictions on exactly the same episodes. Call the supplied starter S. Before inspecting either arm's validation errors, specify one fitting procedure and its selection rule. Fit it without `lower` (U) and with `lower` (D), holding the panels, tuning budget and all other inputs fixed. Remove the channel before feature construction in both training and prediction for U. Verify that deleting or changing it at inference leaves U unchanged within the replay tolerance. Check each prediction has shape (number of episodes, 24), including when a batch contains one episode. Record both fits even if one loses.

Report the changes in RMSE from S to D, S to U and U to D, by panel and station. Only **U to D** estimates the added predictive value of the 50 cm observation for this procedure. Show the paired interval and the range of mean gains after omitting each station in turn without refitting. Check whether removing one station reverses either the sensor gain or the gain over S. A null or negative result is valid evidence.

## Experiment and selection

The `assets` directory contains 62 training and 33 validation episodes, their `*_targets.json` files and source maps. The inputs use a `samples` array. The `labels` object is keyed by sample ID with `site` and a 24-value `target`. For each seed, train only on the eight stations selected by `panel` in `assets/prior_code/method.py` from the sorted list of ten. Validation targets are for diagnosis and selection only. Evaluate both seeds on the same five validation sites. This is a paired sensitivity test with overlapping training panels.

You may change the response model, parameter estimator and calibration. Use only the assigned data. Never pool panels, look up archive values or use station names, IDs, row order or other episodes as prediction features. Predict each episode independently. A single-episode replay and a permutation must agree with the original predictions within 1e-8 °C.

1. Replay the unchanged starter as trial 0. Before any new validation feedback, freeze the code and settings of one no-feedback alternative. Run it once as trial 1 under the same limits.
2. Use at most six attempts after trial 0. Trial 1, failed runs and each refitted control count. One attempt covers both panels. A deterministic diagnostic without another fit costs no attempt. Reserve space for the mechanism test.
3. Before each run log the hypothesis, parent snapshot, test and expected failure. Afterwards preserve code and input digests, elapsed time, failures, diagnostics and the decision. Retain counterevidence.
4. Select once by the lowest unrounded mean of the two validation RMSEs among all valid attempts including trial 0. Break ties by earliest trial. Keep the selected code and settings fixed. Report the mechanism test even if another method wins.

With the upstream `solve` runner, trial 0 is a comparator, never a runner ID. In attempt 1 evaluate the starter and the frozen alternative separately. Record both panels for each fit. Return the better checkpoint (starter on a tie) and include its predictor in that attempt. Select among positive runner IDs using the same rule. If trial 0 wins, record both scientific trial 0 and runner attempt 1. Use validation only to choose among completed fits, never to estimate parameters.

## Metric and uncertainty

For each panel average squared errors over the requested hours and episodes within each station. Average those station MSEs equally and take one square root. Gain means control RMSE minus candidate RMSE in °C. For the primary result compare the starter with the selected method over **all 24 hours and all stations**. Numerical success requires a gain strictly above 0.02 °C on each assessment panel. This practical floor carries no claim about instrument precision.

Decompose each day's MSE into squared mean error and error variance (denominator 24). Apply the same station weights. For a paired 95% interval, draw as many stations as observed with replacement 20,000 times (NumPy PCG64, seed 20270102). Reuse each draw across methods, panels and diagnostic subsets. Recompute each panel's RMSEs before averaging gains and taking any difference. Report the 2.5th and 97.5th percentiles. An interval spanning zero leaves the sign uncertain. Five validation sites and model selection limit inference. Diagnostics never change the ranking. See `rubric.json` for the 10/60/30 point allocation.

## Running a solution

Python 3.12 and NumPy 2.3.5 are available. The starter uses the scalar function `math.erfc` from the standard library. Each stage has one CPU, 768 MiB, 60 seconds, at most 64 output files, 16 MiB of output and no network. Copy `assets/prior_code/` to a writable work area. Run `train.py` and `predict.py` separately with fresh output directories.

| Variable | Training | Prediction |
|---|---|---|
| `PC_PUBLIC` | This directory | Read the protocol here |
| `PC_OUT` | Write `model.json` | Write `predictions.json` |
| `PC_TRAINED` | Unused | Directory containing `model.json` |
| `PC_INPUTS` | Unused | Directory containing `inputs.json` with a `samples` array |

For validation copy `assets/validation.json` to `inputs.json` unchanged and run `python visible.py /path/to/predictions.json` from this directory after prediction. For `solve`, emit validation diagnostics from `train.py` after fitting, since the runner provides training artifacts as feedback. Include an experiment record with the report. The runner or `bind-submission` supplies `submission_identity.json` for the final package.
