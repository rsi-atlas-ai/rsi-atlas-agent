# Precordial ECG Lead Recovery (`ecg-precordial-recovery`)

**Domain**: Medicine & Healthcare · **Version**: `clinical-v1` · **Metric**: `site_balanced_rmse_mV` (minimize, in `mV`)

How reliably can standard precordial ECG leads (`V1, V3, V4, V5, V6`) be reconstructed from reduced limb and chest leads as cardiac physiology shifts from normal sinus rhythm to myocardial infarction and conduction pathology, and finally to a wearable limb-only cross-device regime with authentic baseline wander?

All waveforms come directly from **PTB-XL 1.0.3** (Wagner et al. 2020, *Scientific Data*, DOI [10.1038/s41597-020-0495-6](https://doi.org/10.1038/s41597-020-0495-6), PhysioNet CC-BY 4.0, 100 Hz, `1000.0 counts/mV`), checksum-verified against the published WFDB `.hea` headers. Every episode is a 2.0-second (`200`-sample) physiological window from a unique patient. Training, public development, and sealed assessment clinical sites are globally disjoint across all three nodes.

## Three-Node Chain Overview

| Node | Stage | Cohort & Authorized Inputs | Public Train / Dev (Episodes / Sites) | Starter Dev RMSE (mV), Panels 17 / 43 | Floor (`mV`) | Weights (Starter / Successor / Process) |
|---|---|---|---|---|---|---|
| `node_a` | `beginning` | Clean `NORM`; `{I, II, V2}` -> `{V1, V3, V4, V5, V6}` | 170 / 10 -> 81 / 8 | `0.15074 / 0.15305` | `0.006` | `15 / 55 / 30` |
| `node_b` | `middle` | Clean `MI / CD / HYP / STTC`; `{I, II, V2}` -> `{V1, V3, V4, V5, V6}` | 190 / 10 -> 97 / 8 | `0.20035 / 0.19986` | `0.005` | `15 / 60 / 25` |
| `node_c` | `frontier` | Mixed + authentic `baseline_drift`, unseen ECG hardware; limb-only `{I, II}` -> `{V1, V3, V4, V5, V6}` | 265 / 10 -> 75 / 5 | `0.34321 / 0.34371` | `0.010` | `10 / 60 / 30` |

## Scientific Progression and Post-Node Isolation

- **Node A (`beginning`)**: Reconstructs `{V1, V3, V4, V5, V6}` from `{I, II, V2}` on clean normal sinus rhythm recordings. The starter implements classical instantaneous linear dipole projection (Dower 1980; Kors et al. 1990), which ignores inter-lead propagation phase lag across the chest wall, patient-specific precordial R/S transition geometry, and nonlinear dipole coupling.
- **Node B (`middle`)**: Moves to structural and ischemic cardiac pathology (`MI`, `CD`, `HYP`, `STTC`) on unseen clinical sites with the same `{I, II, V2}` inputs. Wide-QRS conduction delays, ST-T injury vector dissociation, and high-voltage hypertrophy waveforms stress static linear projection. Solvers must decompose error into QRS windows (`+/-60 ms` around deterministic Lead-II R-peaks) vs. ST-T segments and report paired site-block uncertainty.
- **Node C (`frontier`)**: Removes chest anchor `V2` entirely (wearable Einthoven limb-only `{I, II}`), preserves real clinical baseline drift without pre-stripping, and enforces strict cross-device transfer from Schiller `AT-6 C 5.5` / `AT-6 6` training sites to completely unseen recording devices (`CS-12 E`, `AT-6 C 5.8`, `AT-6 C 5.0` on public dev; additional unseen hardware on sealed assessment). Solvers must run a matched-budget control separating baseline-drift decomposition from non-causal multi-lag temporal and frontal-loop dynamics.

## Quick Verification and Isolated Docker Replay

1. **Build the pinned CPU-only `linux/amd64` container image** (see [image/IMAGE_DIGEST.md](image/IMAGE_DIGEST.md)):
   ```bash
   docker build --platform linux/amd64 -t ecg-precordial:v1 image/
   ```
2. **Verify all public SHA-256 allowlists, schemas, and site/patient/device splits**:
   ```bash
   python3 replay.py all --verify-only
   ```
3. **Replay all three visible starters in offline hardened Docker containers** (`--network=none --read-only --cap-drop=ALL --security-opt=no-new-privileges --user=65534:65534 --cpus=1 --memory=768m --memory-swap=768m --pids-limit=128`):
   ```bash
   python3 replay.py all --require-recorded-image
   ```
4. **Run paired site-block bootstrap & QRS/ST-T comparison on development predictions**:
   ```bash
   python3 compare.py b starter_predictions.json candidate_predictions.json
   ```
5. **Run unit tests and 16 negative-fixture validation checks**:
   ```bash
   python3 -m unittest -v test_chain.py
   ```

## Evaluation Boundary

This public tree contains only public training/development inputs, development targets, provenance maps, starter code, protocols, rubrics, visible calibration logs, and verification tools. Sealed held-out evaluation inputs, private ground-truth waveforms, independent evaluators, and sealed reference code are maintained strictly outside this public repository and delivered separately to reviewers.
