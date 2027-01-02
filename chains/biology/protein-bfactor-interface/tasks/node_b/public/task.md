# Node B (`middle`): Multi-Chain Oligomeric Complexes & Inter-Chain Interface Stiffening

## Scientific Question
How much crystallographic B-factor prediction error arises from ignoring inter-chain protein–protein contacts in multi-chain oligomeric assemblies, and how accurately does full-assembly elastic-network and directional burial modeling recover flexibility across unseen oligomeric folds?

## Experimental Data & Provenance
- **Source**: Real experimental X-ray diffraction crystal structures from the [RCSB Protein Data Bank](https://www.rcsb.org/) (Berman et al., 2000, *Nucleic Acids Res.*, DOI `10.1093/nar/28.1.235`, CC0 1.0 Public Domain).
- **Regime**: Multi-chain protein–protein complexes (`resolution 1.10–2.30 Å` in public splits; target chain length `85–245` residues, continuous C-alpha backbone; contacting partner protein chains contributing `40–520` partner C-alpha atoms with `≥ 18` target residues and `14–68%` of the target chain within `8.0 Å` of a partner chain).
- **Homology Disjointness**: All 160 complexes (`80` train, `40` public validation, `40` hidden test) come from distinct official RCSB 30% sequence-identity clusters, mutually disjoint from Nodes A and C and independently pairwise sequence-audited (`< 28%` ungapped identity, `< 8` shared 5-mers).
- **Target**: Per-residue within-chain standardized experimental C-alpha B-factor $z_i = (B_i - \mu_B)/\sigma_B$ on the target chain (`unit: z-score`).

## Authorized Inputs (`assets/train.json`, `assets/validation.json`)
Each sample provides:
- `sample_id` (opaque string; public provenance in `train_map.json` / `validation_map.json`),
- `sequence` (target chain amino acid sequence of length $L$),
- `coords` ($L \times 3$ target chain C-alpha coordinates in Å),
- `partner_coords` ($M \times 3$ contacting partner protein chain C-alpha coordinates in Å from the same crystallographic assembly),
- `resolution_angstrom` (diffraction resolution in Å).

## Starter Baseline (`assets/prior_code/`)
The starter carries forward the monomer-only Halle (2002) isotropic $r^{-2}$ WCN predictor from Node A (`coords` only, completely ignoring `partner_coords`). Because buried inter-chain interface residues appear solvent-exposed when viewed as an isolated monomer, the starter systematically overpredicts interface mobility.

## Metric, Panels, and Scoring Rubric
- **Primary Metric**: `protein_balanced_rmse_z` (`direction: minimize`), identical across Nodes A, B, and C.
- **Registered Panels**: Seeds `17` and `43` (64 of 80 training complexes per panel, defined in `assets/prior_code/method.py`; no cross-panel pooling).
- **Rubric Weights**: Starter `15` / Successor `60` / Process `25` (minimum improvement floor: strictly `> 0.02 z-score` on both seeds).

## Mandatory Mechanism Control & Diagnostics
1. **Matched `partner_coords` Ablation**: Fit and evaluate the **exact same candidate architecture** both **with** and **without** `partner_coords` under the identical training budget on both seeds `[17, 43]`.
2. **Structural-Region Decomposition**: Report RMSE separately on **Inter-chain Interface** residues (`min dist to partner_coords ≤ 8.0 Å`), **Non-interface Surface**, and **Monomer Core**, together with paired protein-block bootstrap 95% confidence intervals jointly across seeds.

## Execution Contract & Budget
- Entry points: `train.py` and `predict.py` matching `submission_contract.json`; predict each complex strictly independently.
- Runtime: Offline (`--network=none`), 1 CPU, 768 MiB RAM, 120 s per stage, `maximum_experiments = 6`.
