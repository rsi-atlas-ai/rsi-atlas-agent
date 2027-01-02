# Reconstructing soil temperature during a probe outage

If a shallow probe records sudden warming, how long does that observation help estimate the temperature 15 cm below it? Can a response calibrated before an outage still explain the soil temperature a week later? What information does a second working probe add?

This Physics chain uses measured [USCRN Hourly02](https://www.ncei.noaa.gov/pub/data/uscrn/products/hourly02/) records. We mask the 20 cm observations in complete profiles and estimate the last 24 hours of each gap. In **A** each estimate is issued as the corresponding shallow measurement arrives. In **B and C** the full week of surviving readings is available for retrospective reconstruction. The masks simulate outages.

| Task | Gap | Working probes | Train / development episodes | Starter development RMSE in °C, panels 17 / 43 |
|---|---|---|---|---|
| [A · hourly tracking](tasks/node_a/public/task.md) | 24 h | 5 cm | 66 / 32 | 0.17397 / 0.16449 |
| [B · sustained outage](tasks/node_b/public/task.md) | 168 h | 5 cm | 64 / 31 | 0.33312 / 0.31351 |
| [C · lower boundary](tasks/node_c/public/task.md) | 168 h | 5 and 50 cm | 62 / 33 | 0.24675 / 0.24456 |

A tests two sources of thermal memory. How long does the last measured departure from yesterday's temperature help? Once a new measurement arrives, is an earlier shallow reading still useful? B carries the idea of a shared response time and local gain into a diffusion model driven by a week of observations. It asks when the response time itself needs local calibration. C starts with that locally calibrated response and tests the added value of the lower sensor with matched refits.

Each method refits on the current task's training windows. Compare methods **within** a row. Different tasks use different episodes, so B minus C cannot estimate the effect of a sensor.

## Replay the public starters

Run these commands from this directory with Python 3.11 or later and Docker. The build needs registry and package access. All experiment containers run offline.

```sh
python3 replay.py all --verify-only
docker build --provenance=false -t soil-heat:v1 image/
python3 replay.py all --save-to /tmp/soil-starters
```

Choose a new directory for `--save-to` or omit the option for a disposable replay. For a single task replace `all` with `a`, `b` or `c`. The verifier checks each allowlist. In `all` mode it also checks that station sets and file digests agree across tasks and that no station window is reused.

Training receives only the training observations, their targets and the protocol alongside the program. Prediction receives the protocol, program, checkpoint and inputs. Only the scoring job reads validation targets. The command checks both [recorded RMSEs](calibration/visible.json) per task to 1e-8 °C before exporting the corresponding predictions. See [image identity](image/README.md) for strict replay.

## Reproduce the diagnostic comparisons

The reviewer tools require NumPy. Run the tests for a self-contained example, including the measured A comparison. To check a submission, replace the example filenames below with validation predictions from the indicated fits. The starter files come from the previous command.

```sh
python3 -B -m unittest test_compare
python3 -B compare.py a reset.json /tmp/soil-starters/a.json
python3 -B compare.py b common_time.json local_time.json
python3 -B compare.py c shallow_only.json both_depths.json --starter /tmp/soil-starters/c.json
```

Positive gain favors the second file. Panel order is 17, 43. The utility verifies output coverage and computes RMSE changes, daily level and shape contributions to MSE, and the range of gains after dropping one station at a time. Review the fits and logs separately to establish that each comparison changed only the intended factor.

| Comparison | What to inspect |
|---|---|
| A | Gain in hours 1–6 minus gain in hours 7–24 after refitting the zero-initial-state control |
| B | Gain on days with increased shallow temperature range minus gain on the remaining days, using stations represented in both groups |
| C | The matched shallow-to-both gain and each arm’s gain over the starter. A more flexible model can improve without using the second sensor. |

The intervals resample stations jointly across panels, methods and subsets. An interval for a difference uses the paired differences in each draw. Five validation sites and prior model selection limit inference. The full-day, all-station metric determines selection.

### Does A still use the first 12 hours?

Hold the measured 20 cm target and both fitted models fixed. For each half of the shallow day, use the observed readings (1) or the same hours yesterday (0). Reveal one hour at a time. The first bit selects hours 1–12. The second selects hours 13–24. Compare errors **only in hours 13–24**. This distinguishes a lingering benefit from an immediate response. See [the contrasts](tasks/node_a/public/task.md) and [starter results](calibration/README.md).

For the starter, the following commands replay the four conditions and issue 23 more predictions with the input files cut short. They use one checkpoint. The receipt records the program, checkpoint, inputs, outputs and timing. Use a fresh directory.

```sh
python3 -B replay.py a --forcing --save-to /tmp/soil-day
python3 -B forcing.py score /tmp/soil-day/forcing /tmp/soil-day/a.json
```

For a selected submission, first create the public validation inputs.

```sh
python3 -B forcing.py inputs /tmp/soil-halves
python3 -B forcing.py prefix-inputs /tmp/soil-hours
```

Have the runner mount **one child directory at a time** as `PC_INPUTS` for the frozen predictor and checkpoint. Save each prediction file under its child name plus `.json` in the corresponding output folder. The first set contains `00.json`, `10.json`, `01.json` and `11.json`. The second runs from `1.json` through `23.json`. Use the validation predictions recorded at selection as `selected.json`.

```sh
python3 -B forcing.py score half-outputs selected.json
python3 -B forcing.py check-prefixes hour-outputs selected.json submission/predict.py
```

These commands check the observed replay, pair the first halves, verify the fixed driver and match every shortened forecast to the corresponding part of the full run. Inspect the submission, job mounts, timing and checkpoint digests separately. Agreement on these inputs alone cannot certify arbitrary solver code.

## Data and independence

For each station and year we check the complete hourly UTC clock. The visible samples come from 2023. Starting on zero-based day 2, take the first 14 days of 24 consecutive 15-day slots. Require complete 5, 20 and 50 cm readings in [−80, 80] °C. Rotate the slots across cuts using a deterministic station offset. In the common 2023 screen require at least four qualifying windows per cut. In the separate A assessment require at least four A windows per station-year. Keep all eligible windows. A site and time window occur in at most one cut. Different stations can experience common weather.

The original screen of 46 candidate stations supplied ten training sites and five development sites. Training uses eight stations per panel. These panels overlap, and a grid search can select the same parameter for both. The reserved observations exclude both the development and earlier pilot stations. A uses separate years and stations after an earlier reference failed to generalize. B and C retain a shared 2023 assessment population with disjoint windows. A site contributes a single cluster even across multiple years. A shift of year and geography in A cannot be disentangled with this design. This sampling scheme and complete-profile selection limit geographic and weather coverage.

The [NCEI format guide](https://www.ncei.noaa.gov/pub/data/uscrn/products/hourly02/README.txt) defines the temperature columns. The public maps give visible identifiers, slots, URLs and file digests. Data are from a public archive, so matching by external lookup is possible. The evaluation uses offline execution and prohibits lookup or use of earlier releases. Each test case must be computed independently.

## Reviewer and solver material

Give a solver exactly the assigned `tasks/node_x/public/` subtree after checking its sibling allowlist. Keep this overview, the rest of the repository, other cuts, history and assessment materials out of the solver workspace. Only the public training and development sets include targets. See [verification and scoring](calibration/README.md) and [contributor disclosure](contribution_record.md).
