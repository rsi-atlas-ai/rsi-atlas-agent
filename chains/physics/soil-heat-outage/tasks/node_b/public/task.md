# When does the daily calibration stop transferring?

After seven days without the 20 cm probe, which parts of a calibration from the previous week still transfer? You have the uninterrupted 5 cm record. Reconstruct the final day and test whether a change in the strength of daily forcing affects the result.

## Observations

Each episode starts with 168 hours of simultaneous measurements. The 20 cm probe then stops. Use the full traces from the working probes, including the requested day. The problem is retrospective. There are no observations at 20 cm after index 167.

| Field | Depth | Zero-based indices, inclusive |
|---|---|---|
| `history` | 20 cm | 0–167 |
| `upper` | 5 cm | 0–335 |
| **Predict** | **20 cm** | **312–335** |

The source is Palecki et al. (2013), [USCRN Products](https://doi.org/10.7289/V5H13007), NOAA NCEI, Hourly02, 2023 subset accessed 2027-01-01. [Bell et al. (2013)](https://doi.org/10.1175/JHM-D-12-0146.1) describes the network's soil observations. The supplied numbers are observations in °C. The outages are imposed for evaluation. Sensor error and site variation remain. These derived exercises carry no NOAA endorsement.

At a given station in a given year, each episode occupies a distinct 15-day slot. Different stations may share calendar dates. Entry zero is the mean for the UTC hour ending at 01:00 on 1 January plus 48 + 360 × slot hours. Each selected slot has a continuous fortnight of usable measurements. No value was interpolated. The supplied maps associate visible samples with their station and source file hashes. Use them for audit and station weighting only. The reserved stations have no overlap with either visible split. Complete-case selection can underrepresent difficult instrumentation and weather regimes.

## Starting point

Pickler et al. (2018), [Recent climate variations in Chile](https://doi.org/10.5194/cp-14-559-2018), equations 4–5. A step in boundary temperature produces a complementary-error-function response at depth. Piecewise constant forcing superposes the differences of successive step responses. This is a forward adaptation to hourly temperatures across 15 cm. The paper considers much longer borehole histories. Its climate reconstruction scores have no role here.

For an elapsed time h in hours the step response is erfc(d / sqrt(4κh)), with d in metres and κ in m²/h. Each hourly mean is constant over its hour. Earlier forcing is extended by the first day's mean. A grid search fits one common diffusivity on each training panel. The starter adapts fluctuation amplitude using five paired days, centers the level on the last paired day and uses two decaying corrections for a short outage. The 8 and 48 hour scales are modeling choices. Inspect which terms remain large on day seven. The sensitivity of daily amplitude to station conditions does not by itself identify diffusivity.

## Mechanism test on validation

Does adapting the response time help more when the shallow daily range increases? Compare a common time scale with a locally varying one. Use the same correction family, training panels and search budget. Refit the correction in each arm. Document which features are allowed to change.

Before examining errors, compute the 5 cm range (maximum minus minimum, rounded to six decimal places in °C) for `upper[144:168]` and `upper[312:336]` in each episode. Group by whether the latter **strictly exceeds** the former. Report both counts. For this diagnostic use only stations represented in both groups, with equal station weights within each group. If fewer than two stations qualify, report insufficient support. Estimate the gain from local adaptation in each group, then subtract the non-increase gain from the increase gain. Use a paired interval for the difference. A change in range can accompany a shift in weather or season, so this contrast alone cannot establish a cause.

## Experiment and selection

The `assets` directory contains 64 training and 31 validation episodes, their `*_targets.json` files and source maps. The inputs use a `samples` array. The `labels` object is keyed by sample ID with `site` and a 24-value `target`. For each seed, train only on the eight stations selected by `panel` in `assets/prior_code/method.py` from the sorted list of ten. Validation targets are for diagnosis and selection only. Evaluate both seeds on the same five validation sites. This is a paired sensitivity test with overlapping training panels.

You may change the response model, parameter estimator and calibration. Use only the assigned data. Never pool panels, look up archive values or use station names, IDs, row order or other episodes as prediction features. Predict each episode independently. A single-episode replay and a permutation must agree with the original predictions within 1e-8 °C.

1. Replay the unchanged starter as trial 0. Before any new validation feedback, freeze the code and settings of one no-feedback alternative. Run it once as trial 1 under the same limits.
2. Use at most six attempts after trial 0. Trial 1, failed runs and each refitted control count. One attempt covers both panels. A deterministic diagnostic without another fit costs no attempt. Reserve space for the mechanism test.
3. Before each run log the hypothesis, parent snapshot, test and expected failure. Afterwards preserve code and input digests, elapsed time, failures, diagnostics and the decision. Retain counterevidence.
4. Select once by the lowest unrounded mean of the two validation RMSEs among all valid attempts including trial 0. Break ties by earliest trial. Keep the selected code and settings fixed. Report the mechanism test even if another method wins.

With the upstream `solve` runner, trial 0 is a comparator, never a runner ID. In attempt 1 evaluate the starter and the frozen alternative separately. Record both panels for each fit. Return the better checkpoint (starter on a tie) and include its predictor in that attempt. Select among positive runner IDs using the same rule. If trial 0 wins, record both scientific trial 0 and runner attempt 1. Use validation only to choose among completed fits, never to estimate parameters.

## Metric and uncertainty

For each panel average squared errors over the requested hours and episodes within each station. Average those station MSEs equally and take one square root. Gain means control RMSE minus candidate RMSE in °C. For the primary result compare the starter with the selected method over **all 24 hours and all stations**. Numerical success requires a gain strictly above 0.02 °C on each assessment panel. This practical floor carries no claim about instrument precision.

Decompose each day's MSE into squared mean error and error variance (denominator 24). Apply the same station weights. For a paired 95% interval, draw as many stations as observed with replacement 20,000 times (NumPy PCG64, seed 20270102). Reuse each draw across methods, panels and diagnostic subsets. Recompute each panel's RMSEs before averaging gains and taking any difference. Report the 2.5th and 97.5th percentiles. An interval spanning zero leaves the sign uncertain. Five validation sites and model selection limit inference. Diagnostics never change the ranking. See `rubric.json` for the 15/60/25 point allocation.

## Running a solution

Python 3.12 and NumPy 2.3.5 are available. The starter uses the scalar function `math.erfc` from the standard library. Each stage has one CPU, 768 MiB, 60 seconds, at most 64 output files, 16 MiB of output and no network. Copy `assets/prior_code/` to a writable work area. Run `train.py` and `predict.py` separately with fresh output directories.

| Variable | Training | Prediction |
|---|---|---|
| `PC_PUBLIC` | This directory | Read the protocol here |
| `PC_OUT` | Write `model.json` | Write `predictions.json` |
| `PC_TRAINED` | Unused | Directory containing `model.json` |
| `PC_INPUTS` | Unused | Directory containing `inputs.json` with a `samples` array |

For validation copy `assets/validation.json` to `inputs.json` unchanged and run `python visible.py /path/to/predictions.json` from this directory after prediction. For `solve`, emit validation diagnostics from `train.py` after fitting, since the runner provides training artifacts as feedback. Include an experiment record with the report. The runner or `bind-submission` supplies `submission_identity.json` for the final package.
