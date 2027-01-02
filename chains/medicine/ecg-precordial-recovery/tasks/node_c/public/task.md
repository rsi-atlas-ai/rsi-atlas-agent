# Node C — Wearable Limb-Only Precordial Recovery Across Unseen Devices and Baseline Drift

## Research Question

When the chest anchor `V2` is removed completely — leaving only **wearable-compatible Einthoven limb leads `{I, II}`** — and deployment shifts simultaneously to **unseen clinical sites, unseen ECG recording hardware, and authentic baseline wander**, how much precordial waveform fidelity (`V1, V3, V4, V5, V6`) can be recovered through drift decomposition and non-causal frontal vectorcardiographic dynamics?

## Authorized Data and Assets

- **Source**: Authentic 100 Hz 12-lead ECG recordings from **PTB-XL 1.0.3** (Wagner et al. 2020, *Scientific Data*, CC-BY 4.0), verified against WFDB `.hea` 16-bit checksums at `1000.0 counts/mV`.
- **Population**: Human-validated mixed normal (`NORM`) and pathological (`MI, CD, HYP, STTC`) recordings, explicitly retaining authentic PTB-XL `baseline_drift`-annotated recordings without pre-stripping low-frequency wander. Each episode is a 2.0-second (`200`-sample @ `100 Hz`) window.
- **Authorized Input Leads**: **ONLY limb leads `I` and `II`** in `mV` (chest anchor `V2` is completely absent).
- **Target Leads**: Synchronous `V1`, `V3`, `V4`, `V5`, and `V6` waveforms in `mV` (`5 x 200 = 1,000` values per episode).
- **Strict Site, Patient, AND Device Disjointness**: One recording per unique patient.
  - `assets/train.json`, `assets/train_targets.json`, `assets/train_map.json`: **265 patients (35 drift-annotated) across 10 clinical sites** recorded exclusively on Schiller `AT-6 C 5.5` and `AT-6 6` devices.
  - `assets/validation.json`, `assets/validation_targets.json`, `assets/validation_map.json`: **75 patients (24 drift-annotated) across 5 unseen sites** recorded exclusively on unseen devices (`CS-12 E`, `AT-6 C 5.8`, `AT-6 C 5.0`).
  - **Held-out assessment**: 83 patients (23 drift-annotated) across 6 previously unused sites recorded exclusively on unseen devices (`CS-12`, `AT-6 C`, `AT-6 C 5.8`, `AT-6 C 5.3`).

## Registered Panels and Metric

- **Registered seeds (site panels)**:
  - Seed `17`: 8 training sites (`site_01, site_04, site_05, site_07, site_08, site_09, site_11, site_13`).
  - Seed `43`: 8 training sites (`site_01, site_07, site_08, site_09, site_11, site_13, site_14, site_15`).
- **Metric**: `site_balanced_rmse_mV` (`direction: "minimize"`).
- **Improvement floor**: `minimum_reference_gain = 0.010 mV` (10 uV) strictly exceeded on both panels.

## Starter Baseline (`assets/prior_code/`)

The starter fits instantaneous linear limb-only projection (`[1, I, II] -> [V1, V3, V4, V5, V6]`) independently on each panel. Removing `V2` eliminates direct measurement of the anteroposterior (`z`) cardiac axis, while raw regression couples low-frequency limb baseline wander directly into precordial predictions across mismatched hardware front-ends.

## Rules, Required Mechanism Test, and Submission Contract

1. **Isolation**: Use only files inside this public directory. No external data, no network calls, no IDs or device metadata as features, and no cross-episode conditioning. Predict every episode independently.
2. **Required Mechanism Test**: Run a matched-budget control comparing:
   - (i) raw instantaneous `{I, II}` starter,
   - (ii) drift-separated instantaneous `{I, II}` control, and
   - (iii) drift-separated + non-causal multi-lag temporal and frontal-loop-axis reconstruction.
   Test explicitly whether multi-lag temporal dynamics recover anteroposterior precordial phase information beyond static Einthoven projection and baseline detrending, and report QRS vs. ST-T error decomposition and paired site-block uncertainty (`compare.py`).
3. **Interface**: `train.py -> model.json`, `predict.py -> predictions.json` validated via `visible.py`.
4. **Budget**: `60 s` wall clock, `1` CPU, `768 MiB` RAM, no GPU, `16 MiB` output, `max_files = 64`, `maximum_experiments = 6`.
