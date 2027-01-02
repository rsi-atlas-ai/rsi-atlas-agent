# Node B — Precordial ECG Recovery Under Cardiac Pathology Regime Shift (`MI / CD / HYP / STTC`)

## Research Question

When cardiac electrophysiology shifts from normal sinus rhythm to structural and ischemic pathology — **Myocardial Infarction (`MI`)**, **Conduction Disturbance (`CD`)**, **Hypertrophy (`HYP`)**, and **ST/T Change (`STTC`)** — how effectively can temporal and morphology-aware precordial lead reconstruction generalize across unseen clinical sites using `{I, II, V2}`?

## Authorized Data and Assets

- **Source**: Authentic 100 Hz 12-lead ECG recordings from **PTB-XL 1.0.3** (Wagner et al. 2020, *Scientific Data*, CC-BY 4.0), verified against WFDB `.hea` 16-bit checksums at `1000.0 counts/mV`.
- **Population**: Human-validated, artifact-free recordings carrying at least one diagnostic pathology superclass in `{MI, CD, HYP, STTC}` at SCP likelihood `>= 50%`, without annotated baseline drift, static/burst noise, electrode faults, or pacemakers. Each episode is a 2.0-second (`200`-sample @ `100 Hz`) window.
- **Authorized Input Leads**: Synchronous `I`, `II`, and `V2` waveforms in `mV`.
- **Target Leads**: Synchronous `V1`, `V3`, `V4`, `V5`, and `V6` waveforms in `mV` (`5 x 200 = 1,000` values per episode).
- **Strict Site & Patient Disjointness**: One recording per unique patient.
  - `assets/train.json`, `assets/train_targets.json`, `assets/train_map.json`: **190 pathological patients across 10 clinical sites**.
  - `assets/validation.json`, `assets/validation_targets.json`, `assets/validation_map.json`: **97 pathological patients across 8 unseen clinical sites**.
  - **Held-out assessment**: 83 pathological patients across 10 previously unused clinical sites disjoint from all public splits.

## Registered Panels and Metric

- **Registered seeds (site panels)**:
  - Seed `17`: 8 training sites (`site_01, site_04, site_05, site_07, site_08, site_09, site_11, site_13`).
  - Seed `43`: 8 training sites (`site_01, site_07, site_08, site_09, site_11, site_13, site_14, site_15`).
- **Metric**: `site_balanced_rmse_mV` (`direction: "minimize"`).
- **Improvement floor**: `minimum_reference_gain = 0.005 mV` (5 uV) strictly exceeded on both panels.

## Starter Baseline (`assets/prior_code/`)

The starter fits the same classical instantaneous linear dipole projection (`[1, I, II, V2] -> [V1, V3, V4, V5, V6]`) independently on each pathological panel. In cardiac pathology, delayed intraventricular activation (bundle branch block, hemiblock) introduces large inter-lead QRS phase shifts, while myocardial ischemia and hypertrophy dissociate the ST-T repolarization vector from the QRS depolarization dipole and produce extreme voltage amplitudes (`2–4 mV`) that penalize naive unnormalized nonlinearities.

## Rules, Required Mechanism Test, and Submission Contract

1. **Isolation**: Use only files inside this public directory. No external data, no network calls, no IDs as features, and no cross-episode conditioning. Predict every episode independently. Note: `validation_map.json` diagnostic labels may be used ONLY for post-hoc validation error diagnostics — never as model inputs (held-out `inputs.json` contains waveforms only).
2. **Required Mechanism Test**: Decompose error into QRS-complex windows (`+/-60 ms` around deterministic Lead-II R-peaks) vs. ST-T/non-QRS segments (using `compare.py`), compare instantaneous linear projection against a phase-lag and morphology-conditioned candidate under identical budget, stratify validation error by pathology superclass, and report paired site-block uncertainty.
3. **Interface**: `train.py -> model.json`, `predict.py -> predictions.json` validated via `visible.py`.
4. **Budget**: `60 s` wall clock, `1` CPU, `768 MiB` RAM, no GPU, `16 MiB` output, `max_files = 64`, `maximum_experiments = 6`.
