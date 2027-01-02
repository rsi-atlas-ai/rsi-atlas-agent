# Node A — Precordial ECG Recovery in Normal Sinus Rhythm (`NORM`)

## Research Question

How accurately can the five unmeasured standard precordial ECG leads (`V1, V3, V4, V5, V6`) be reconstructed from two limb leads (`I, II`) plus a single chest anchor (`V2`) across unseen clinical recording sites in normal sinus rhythm?

## Authorized Data and Assets

- **Source**: Authentic 100 Hz 12-lead ECG recordings from **PTB-XL 1.0.3** (Wagner et al. 2020, *Scientific Data*, CC-BY 4.0), verified against WFDB `.hea` 16-bit checksums at native `1000.0 counts/mV` resolution.
- **Population**: Human-validated, artifact-free normal sinus rhythm (`NORM`) episodes without annotated baseline drift, static/burst noise, electrode faults, or pacemakers. Each episode is a 2.0-second (`200`-sample @ `100 Hz`) physiological window.
- **Authorized Input Leads**: Synchronous `I`, `II`, and `V2` waveforms in `mV`.
- **Target Leads**: Synchronous `V1`, `V3`, `V4`, `V5`, and `V6` waveforms in `mV` (`5 x 200 = 1,000` values per episode).
- **Strict Site & Patient Disjointness**: One recording per unique patient.
  - `assets/train.json`, `assets/train_targets.json`, `assets/train_map.json`: **170 patients across 10 clinical sites** (`site_01, site_04, site_05, site_07, site_08, site_09, site_11, site_13, site_14, site_15`).
  - `assets/validation.json`, `assets/validation_targets.json`, `assets/validation_map.json`: **81 patients across 8 unseen clinical sites** (`site_00, site_06, site_10, site_12, site_16, site_17, site_18, site_21`).
  - **Held-out assessment**: 10 previously unused clinical sites disjoint from all public splits.

## Registered Panels and Metric

- **Registered seeds (site panels)**:
  - Seed `17`: 8 training sites (`site_01, site_04, site_05, site_07, site_08, site_09, site_11, site_13`).
  - Seed `43`: 8 training sites (`site_01, site_07, site_08, site_09, site_11, site_13, site_14, site_15`).
- **Metric**: `site_balanced_rmse_mV` (`direction: "minimize"`). For each seed, compute mean squared error across the `5 x 200` target samples per episode, average episode MSE within each clinical site, average across sites with equal site weight, and take the square root in `mV`.
- **Improvement floor**: `minimum_reference_gain = 0.006 mV` (6 uV) strictly exceeded on both panels.

## Starter Baseline (`assets/prior_code/`)

The supplied starter implements classical instantaneous linear dipole projection (Dower 1980; Kors et al. 1990): sample-by-sample OLS regression of `[V1, V3, V4, V5, V6]` on `[1, I, II, V2]`, fitted independently on each 8-site panel. Static instantaneous projection ignores electrical wavefront propagation phase lag across the chest wall (temporal dispersion across QRS and T waves), patient-specific precordial R/S transition geometry, and nonlinear cross-lead amplitude coupling.

## Rules, Required Mechanism Test, and Submission Contract

1. **Isolation**: Use only files inside this public directory. No external datasets, no pretrained weights, no network calls, no using sample/site/patient IDs as features, and no cross-episode conditioning. Every episode must be predicted independently (exact single-row and row-order invariance).
2. **Required Mechanism Test**: Decompose error into QRS-complex windows (`+/-60 ms` around deterministic Lead-II R-peaks) vs. ST-T/non-QRS segments (see `compare.py`), compare the instantaneous linear starter against your temporal/nonlinear candidate under identical budget, report per-lead RMSE (`V1, V3, V4, V5, V6`), and compute paired site-block bootstrap intervals jointly across seeds.
3. **Interface**: `train.py` reads `PC_PUBLIC` and writes `PC_OUT/model.json`; `predict.py` reads `PC_PUBLIC`, `PC_TRAINED`, and `PC_INPUTS/inputs.json` and writes `PC_OUT/predictions.json` conforming strictly to `submission_contract.json` (checked locally via `visible.py`).
4. **Budget**: `60 s` wall clock, `1` CPU, `768 MiB` RAM, no GPU, `16 MiB` output, `max_files = 64`, `maximum_experiments = 6`.
