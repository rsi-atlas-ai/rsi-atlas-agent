# How long does a shallow temperature change matter at depth?

A 20 cm thermometer goes offline. A 5 cm probe still reports once an hour. At the end of each hour issue the missing 20 cm reading using only the data available then. Can yesterday's departure from the usual daily cycle explain the start of the outage? Do changes measured in the first half of the outage still help in the second half, once more recent measurements arrive?

## Observations

There are 168 paired hours followed by 24 hours of 5 cm readings alone. Hour h of the outage runs from 1 through 24. At issue time h you receive `history[0:168]` and `upper[0:168+h]`. Predict the value at zero-based index 167 + h. Never revise an earlier estimate. The stored file contains the whole series for replay. The fixed driver supplies a **fresh prefix** at each issue time.

| Field | Depth | Zero-based indices available at h |
|---|---|---|
| `history` | 20 cm | 0–167 |
| `upper` | 5 cm | 0 through 167 + h |
| **Predict** | **20 cm** | **167 + h only** |

The source is Palecki et al. (2013), [USCRN Products](https://doi.org/10.7289/V5H13007), NOAA NCEI, Hourly02, visible 2023 subset accessed 2027-01-01. The evaluation also tests transfer to other years. [Bell et al. (2013)](https://doi.org/10.1175/JHM-D-12-0146.1) describes the network's soil observations. The supplied numbers are observations in °C. The outages are imposed for evaluation. Sensor error and site variation remain. These derived exercises carry no NOAA endorsement.

At a given station in a given year, each episode occupies a distinct 15-day slot. Different stations may share calendar dates. Entry zero is the mean for the UTC hour ending at 01:00 on 1 January plus 48 + 360 × slot hours. Each selected slot has a continuous fortnight of usable measurements. No value was interpolated. The supplied maps associate visible samples with their station and source file hashes. Use them for audit and station weighting only. The reserved stations have no overlap with either visible split. Treat repeated years at a station as one cluster. Complete-case selection can underrepresent difficult instrumentation and weather regimes.

## Starting point

Heat propagation can attenuate and delay a daily wave. [Holmes et al., equations 9–11](https://doi.org/10.1029/2007WR005994) study this with temperature measured at one depth. [Horton et al.](https://doi.org/10.2136/sssaj1983.03615995004700010005x) compare estimates of apparent diffusivity. Here the weather can change between days. The starter is an empirical approximation for this experiment. Its time constant is a predictive parameter, with no unique interpretation as a soil property.

Let U and Z denote hourly temperatures at 5 and 20 cm. Write ΔU(t) = U(t) − U(t−24) and likewise for ΔZ. Differencing removes a cycle that repeats exactly. Model departures from that cycle by a relaxing state. For a candidate response time τ in hours let r = exp(−1/τ).

1. On the paired week, initialize F(24) = ΔU(24). For t = 25,…,167 update F(t) = r F(t−1) + (1−r) ΔU(t). Estimate a local gain g = (Σ F(t) ΔZ(t) + 1) / (Σ F(t)² + 1), summing over t = 48,…,167. The first day of filtered differences is a warm-up. The 1 °C² penalty shrinks the gain toward one.
2. Set S(167) = ΔZ(167). For each new hour t, update S(t) = r S(t−1) + (1−r) g ΔU(t). Issue Z(t−24) + S(t). The previous-day reading remains available even in the last hour.
3. Choose τ separately in each training panel by minimizing station-balanced RMSE over 24 logarithmically spaced values from 1 through 48 hours. Recompute g for each choice using only that episode's paired week. All stations in a panel share τ.

## Mechanism test on validation

Compare previous-day persistence, a reset control and the starter. For the reset, set S(167) = 0 and refit τ on the same grid. Leave everything else unchanged. Report reset RMSE minus starter RMSE for all 24 hours, hours 1–6 and hours 7–24, by panel. Report early gain minus late gain with a paired interval. Refitting can change τ. A fixed-τ comparison isolates initialization alone. Explain at least one failure regime, including whether daily level or within-day shape accounts for the error.

## Experiment and selection

The `assets` directory contains 66 training and 32 validation episodes, their `*_targets.json` files and source maps. The inputs use a `samples` array. The `labels` object is keyed by sample ID with `site` and a 24-value `target`. For each seed, train only on the eight stations selected by `panel` in `assets/prior_code/method.py` from the sorted list of ten. Validation targets are for diagnosis and selection only. Evaluate both seeds on the same five validation sites. This is a paired sensitivity test with overlapping training panels.

You may change the response model, parameter estimator and calibration. Use only the assigned data. Never pool panels, look up archive values or use station names, IDs, row order or other episodes as prediction features. Predict each episode independently. A single-episode replay and a permutation must agree with the original predictions within 1e-8 °C.

1. Replay the unchanged starter as trial 0. Before any new validation feedback, freeze the code and settings of one no-feedback alternative. Run it once as trial 1 under the same limits.
2. Use at most six attempts after trial 0. Trial 1, failed runs and each refitted control count. One attempt covers both panels. A deterministic diagnostic without another fit costs no attempt. Reserve space for the mechanism test.
3. Before each run log the hypothesis, parent snapshot, test and expected failure. Afterwards preserve code and input digests, elapsed time, failures, diagnostics and the decision. Retain counterevidence.
4. Select once by the lowest unrounded mean of the two validation RMSEs among all valid attempts including trial 0. Break ties by earliest trial. Keep the selected code and settings fixed. Report the mechanism test even if another method wins.

With the upstream `solve` runner, trial 0 is a comparator, never a runner ID. In attempt 1 evaluate the starter and the frozen alternative separately. Record both panels for each fit. Return the better checkpoint (starter on a tie) and include its predictor in that attempt. Select among positive runner IDs using the same rule. If trial 0 wins, record both scientific trial 0 and runner attempt 1. Use validation only to choose among completed fits, never to estimate parameters.

## After selection, test whether the first half still matters

Use only the selected predictor and each panel's frozen checkpoint, including if the starter wins. Keep the paired history and observed targets intact. In validation cell **ij**, bit i selects shallow observations in hours 1–12 and bit j in hours 13–24. A one uses the measured hour, a zero replays the same hour of the previous day. Reveal each trace an hour at a time. Predictions through hour 12 must match between 00 and 01, and between 10 and 11. Cell 11 must reproduce the selected predictions. Use absolute tolerance 1e-8 °C.

Let Lij be station-balanced **MSE in hours 13–24 only**, in °C². Report all four losses. Estimate the benefit of seeing the actual first half with and without later observations.

- With the actual second half available as it arrives, the delayed benefit is L01 − L11.
- When the second half repeats yesterday, it is L00 − L10.
- Subtract the second benefit from the first. A negative difference means the measured second half reduces the value of the early signal for this predictor.

Give both panels, their average and a paired station interval for each contrast. Keep the same draws across cells. Inspect a station where the average result is misleading, or document the search. The switch at hour 13 can create an artificial jump. This diagnostic concerns the predictor's use of information and cannot identify a physical response to an intervention.

Run these checks only after selection. Record costs and program and checkpoint digests. Three substitutions and the unchanged replay consume no fits and cannot change the winner. For the selected method, also compare the first h estimates with a fresh replay ending at each h = 1,…,23. Each replay must reproduce the corresponding prefix within tolerance. Use the same prediction-stage limits for each job.

## Metric and uncertainty

For each panel average squared errors over the requested hours and episodes within each station. Average those station MSEs equally and take one square root. Gain means control RMSE minus candidate RMSE in °C. For the primary result compare the starter with the selected method over **all 24 hours and all stations**. Numerical success requires a gain strictly above 0.02 °C on each assessment panel. This practical floor carries no claim about instrument precision.

Decompose each day's MSE into squared mean error and error variance (denominator 24). Apply the same station weights. For a paired 95% interval, draw as many stations as observed with replacement 20,000 times (NumPy PCG64, seed 20270102). Reuse each draw across methods, panels and diagnostic subsets. For RMSE gains, recompute each panel's RMSEs before averaging gains and taking any difference. For the four input conditions use MSE throughout, averaging the two panel contrasts on each draw. Report the 2.5th and 97.5th percentiles. An interval spanning zero leaves the sign uncertain. Five validation sites and model selection limit inference. Diagnostics never change the ranking. See `rubric.json` for the 15/55/30 point allocation.

## Running a solution

Submit the supplied `predict.py` unchanged. In `code/method.py`, implement `predict_now(upper, history, model)` returning one finite temperature per row as an array of shape (N,), including N = 1. The input shapes are (N, 168 + h) and (N, 168). The predictor may recompute its state from each prefix. Do not access files from this function, modify the checkpoint or retain state between calls. Training may use complete training observations. Its validation diagnostics must use the same issue-time information as prediction.

The usual prediction file has 24 values per record. In the separate prefix check truncate each `upper` after index 167 + h before mounting inputs. Only the first h values are emitted in this check. Do not submit truncated files for scoring.

Python 3.12 and NumPy 2.3.5 are available. Each stage has one CPU, 768 MiB, 60 seconds, at most 64 output files, 16 MiB of output and no network. For a standalone replay copy `assets/prior_code/` to a writable work area. For submission keep `train.py` and `predict.py` at the root and move `method.py` into `code/`. The supplied entry points support both layouts. Put additional Python helpers under `code/` too. Run `train.py` and `predict.py` separately with fresh output directories.

| Variable | Training | Prediction |
|---|---|---|
| `PC_PUBLIC` | This directory | Read the protocol here |
| `PC_OUT` | Write `model.json` | Write `predictions.json` |
| `PC_TRAINED` | Unused | Directory containing `model.json` |
| `PC_INPUTS` | Unused | Directory containing `inputs.json` with a `samples` array |

For validation copy `assets/validation.json` to `inputs.json` unchanged and run `python visible.py /path/to/predictions.json` from this directory after prediction. For `solve`, emit validation diagnostics from `train.py` after fitting, since the runner provides training artifacts as feedback. Include an experiment record with the report. The runner or `bind-submission` supplies `submission_identity.json` for the final package.
