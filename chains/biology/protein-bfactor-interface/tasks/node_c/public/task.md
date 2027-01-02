# Node C (`frontier`): Moderate-Resolution (`2.10–3.00 Å`) & Ligand/Cofactor-Bound Active-Site Transfer

## Scientific Question
At moderate crystallographic diffraction resolution (`2.10–3.00 Å`), where refinement B-factor restraints smooth local backbone profiles and organic ligands or cofactors occupy active pockets, how accurately can joint protein–ligand elastic-network and resolution-aware modeling predict residue flexibility — and does explicit ligand steric stiffening measurably improve active-pocket B-factor accuracy beyond general protein burial?

## Experimental Data & Provenance
- **Source**: Real experimental X-ray diffraction crystal structures from the [RCSB Protein Data Bank](https://www.rcsb.org/) (Berman et al., 2000, *Nucleic Acids Res.*, DOI `10.1093/nar/28.1.235`, CC0 1.0 Public Domain).
- **Regime**: Single-chain monomeric holo-proteins solved at moderate diffraction resolution (`2.10–3.00 Å` in public splits; chain length `85–265` residues, continuous C-alpha backbone) containing genuinely bound non-water organic `HETATM` ligands or cofactors (excluding common crystallization ions/buffers; `10–140` ligand heavy atoms containing carbon, directly contacting `≥ 8` target residues within `6.0 Å`). Restricting to monomeric holo-crystals removes crystal-packing oligomer confounders so active-site ligand stiffening is cleanly isolated.
- **Homology Disjointness**: All 160 holo-complexes (`80` train, `40` public validation, `40` hidden test) belong to distinct official RCSB 30% sequence-identity clusters, mutually disjoint from Nodes A and B and pairwise sequence-audited (`< 28%` ungapped identity, `< 8` shared 5-mers).
- **Target**: Per-residue within-chain standardized experimental C-alpha B-factor $z_i = (B_i - \mu_B)/\sigma_B$ (`unit: z-score`).

## Authorized Inputs (`assets/train.json`, `assets/validation.json`)
Each sample provides:
- `sample_id` (opaque string; public provenance including bound ligand chemical component IDs in `train_map.json` / `validation_map.json`),
- `sequence` (target chain amino acid sequence of length $L$),
- `coords` ($L \times 3$ target chain C-alpha coordinates in Å),
- `ligand_coords` ($K \times 3$ heavy-atom coordinates of bound organic `HETATM` ligand/cofactor(s) in Å),
- `resolution_angstrom` (diffraction resolution in `[2.10, 3.00] Å`).

## Starter Baseline (`assets/prior_code/`)
The starter uses protein-only Halle (2002) isotropic $r^{-2}$ WCN (`coords` only), ignoring `ligand_coords`, collective elastic-network modes, directional exposure, and resolution-conditioned B-factor profile smoothing.

## Metric, Panels, and Scoring Rubric
- **Primary Metric**: `protein_balanced_rmse_z` (`direction: minimize`), unified across all three nodes.
- **Registered Panels**: Seeds `17` and `43` (64 of 80 training holo-complexes per panel, defined in `assets/prior_code/method.py`; no cross-panel pooling).
- **Rubric Weights**: Starter `10` / Successor `60` / Process `30` (minimum improvement floor: strictly `> 0.02 z-score` on both seeds).

## Mandatory Mechanism Control & Diagnostics
1. **Matched `ligand_coords` Ablation**: Fit and evaluate the **exact same candidate procedure** both **with** and **without** `ligand_coords` under identical training budget on both seeds `[17, 43]`.
2. **Active-Pocket vs. Distal Decomposition**: Report RMSE separately on **Active-Site Pocket** residues (`min dist to ligand_coords ≤ 6.0 Å`) versus **Distal Protein** residues (`> 6.0 Å`), along with paired protein-block bootstrap 95% confidence intervals jointly across seeds. Be honest if whole-protein ligand gains are modest while active-pocket improvements are localized.

## Execution Contract & Budget
- Entry points: `train.py` and `predict.py` matching `submission_contract.json`; predict each complex strictly independently.
- Runtime: Offline (`--network=none`), 1 CPU, 768 MiB RAM, 120 s per stage, `maximum_experiments = 6`.
