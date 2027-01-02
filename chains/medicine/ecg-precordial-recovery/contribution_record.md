# Contribution Record

Proposing contributor — Junhao Chen, Tsinghua University (GitHub `@yisuanwang`).

## Scope and AI-Assistance Disclosure

The contributor defined the clinical research question, the three-stage electrophysiological progression (`NORM` -> pathology regime shift -> limb-only cross-device wearable shift), the global site/patient/device disjointness policy, and all verification requirements. An AI coding assistant (Antigravity) assisted extensively with PTB-XL metadata screening, WFDB checksum parsing, experimental validation, starter and sealed-reference implementation, container packaging, unit testing, and documentation drafting. All datasets were downloaded directly from PhysioNet PTB-XL 1.0.3, checksum-verified against the published WFDB `.hea` headers, and executed end-to-end inside the pinned offline Docker container. Human domain review, CRediT role assignment, and benchmark acceptance remain with the RSI-Atlas reviewers.

## Data and Scientific Attribution

- **PTB-XL 1.0.3 Dataset (CC-BY 4.0)**: Wagner, P., Strodthoff, N., Bousseljot, R.-D., Kreiseler, D., Lunze, F. I., Samek, W., & Schaeffter, T. (2020). PTB-XL, a large publicly available electrocardiography dataset. *Scientific Data*, 7(1), 154. DOI: [10.1038/s41597-020-0495-6](https://doi.org/10.1038/s41597-020-0495-6). Hosted on PhysioNet (version 1.0.3, DOI: [10.13026/kfzx-aw45](https://doi.org/10.13026/kfzx-aw45)).
- **PhysioNet Platform**: Goldberger, A., Amaral, L., Glass, L., Hausdorff, J., Ivanov, P. C., Mark, R., ... & Stanley, H. E. (2000). PhysioBank, PhysioToolkit, and PhysioNet: Components of a new research resource for complex physiologic signals. *Circulation*, 101(23), e215-e220.
- **Starter Dipole Projection Literature**:
  - Dower, G. E., Machado, H. B., & Osborne, J. A. (1980). On deriving the electrocardiogram from vectorcardiographic leads. *Clinical Cardiology*, 3(2), 87-95 (DOI: [10.1002/clc.1980.3.2.87](https://doi.org/10.1002/clc.1980.3.2.87)).
  - Kors, J. A., van Herpen, G., Sittig, A. C., & van Bemmel, J. H. (1990). Reconstruction of the Frank vectorcardiogram from standard electrocardiographic leads: diagnostic comparison of different methods. *European Heart Journal*, 11(12), 1083-1092 (DOI: [10.1093/oxfordjournals.eurheartj.a059647](https://doi.org/10.1093/oxfordjournals.eurheartj.a059647)).

All recordings in this benchmark are de-identified open clinical waveforms redistributed under CC-BY 4.0 with full record-level provenance (`ecg_id`, `patient_id`, `site`, `device`, `wfdb_record`, window indices) in `train_map.json` and `validation_map.json`. No third-party paper text, figures, external repositories, pretrained checkpoints, credentials, or private evaluation labels are included in this public repository. All non-public evaluation inputs, ground-truth labels, independent evaluators, and sealed reference code are delivered separately via the reviewer handoff archive.
