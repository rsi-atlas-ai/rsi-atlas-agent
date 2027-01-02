# Node A (`beginning`): Crystallographic Flexibility in High-Resolution Isolated Monomers

## Scientific Question
How accurately do structural packing density, collective elastic-network modes, directional surface exposure, and local backbone geometry predict residue-level crystallographic C-alpha B-factor profiles across unseen monomeric protein folds at high diffraction resolution (`0.90–1.80 Å`)?

## Experimental Data & Provenance
- **Source**: Real experimental X-ray diffraction crystal structures from the [RCSB Protein Data Bank](https://www.rcsb.org/) (Berman et al., 2000, *Nucleic Acids Res.*, DOI `10.1093/nar/28.1.235`, CC0 1.0 Public Domain).
- **Regime**: Strictly single-chain isolated monomers (`1` polymer chain in both deposited structure and biological assembly, no large bound organic ligands, continuous C-alpha backbone with consecutive distances in `[2.5, 4.2] Å`, diffraction resolution `0.90–1.80 Å` in the public splits).
- **Homology Disjointness**: All 160 structures (`80` train, `40` public validation, `40` hidden test) belong to distinct official RCSB 30% sequence-identity MMseqs2 clusters and pass an independent pairwise sequence audit (`< 28%` ungapped alignment identity and `< 8` shared 5-mers across all splits and across Nodes A, B, and C).
- **Target**: Within-chain standardized experimental C-alpha B-factor:
  $$z_i = \frac{B_i - \mu_B}{\sigma_B} \quad (\text{unit: z-score})$$
  Normalizing within each protein chain removes crystal-specific Wilson B-factor offsets and cryocooling scale differences while isolating relative structural flexibility.

## Authorized Inputs (`assets/train.json`, `assets/validation.json`)
Each sample provides:
- `sample_id` (opaque string; provenance in `train_map.json` / `validation_map.json`),
- `sequence` (standard 20-letter amino acid string of length $L \in [85, 245]$),
- `coords` ($L \times 3$ array of target-chain C-alpha Cartesian coordinates in Å),
- `resolution_angstrom` (experimental crystallographic diffraction resolution in Å).

No external databases, PDB lookups, pretrained weights, or cross-protein conditioning at inference time are permitted.

## Starter Baseline (`assets/prior_code/`)
The starter implements the classical single-parameter isotropic **Weighted Contact Number (WCN)** of Halle (2002, *PNAS*, DOI `10.1073/pnas.032522499`), $w_i = \sum_{j \neq i} r_{ij}^{-2}$, mapped linearly to predicted z-score B-factors on each registered 64-protein panel (`seeds: [17, 43]`).

**Known Physical Limitation**: Isotropic $r^{-2}$ packing ignores collective normal-mode fluctuations (Gaussian Network Model, Bahar et al. 1997, DOI `10.1016/S1359-0278(97)00024-2`), directional surface concavity/protrusion (half-sphere exposure), local secondary-structure rigidity ($\alpha$-helix vs. $\beta$-strand vs. loop), and N/C-terminal chain-end dynamics.

## Metric, Panels, and Scoring Rubric
- **Primary Metric**: `protein_balanced_rmse_z` (`direction: minimize`) — compute residue MSE within each protein chain, average equally across protein chains (so short and long proteins have equal weight), then take the square root.
- **Registered Panels**: Seeds `17` and `43` each select a deterministic 80% subset (`64` of `80` training folds, dropping disjoint 16-fold subsets) defined in `assets/prior_code/method.py`. Train each seed strictly on its own panel.
- **Rubric Weights**: Starter `15` / Successor `55` / Process `30` (minimum improvement floor: strictly `> 0.02 z-score` on both seeds).

## Mandatory Mechanism Tests & Diagnostics
1. Decompose validation RMSE across **Core** (top 35% WCN), **Surface** (non-terminal exposed), and **Termini** (within 5 residues of N/C chain ends) using `compare.py`.
2. Run at least one matched single-factor ablation under identical training budget isolating the contribution of collective elastic-network or geometric features, and report paired protein-block bootstrap 95% confidence intervals jointly across seeds `[17, 43]`.

## Execution Contract & Budget
- Entry points: `train.py` (reads `PC_PUBLIC`, writes `PC_OUT/model.json`) and `predict.py` (reads `PC_PUBLIC`, `PC_TRAINED`, `PC_INPUTS`, writes `PC_OUT/predictions.json`).
- Runtime: Offline (`--network=none`), 1 CPU, 768 MiB RAM, 120 s per stage, `maximum_experiments = 6`.
- Local visible check: `python3 visible.py <predictions.json>` (values must be finite in `[-10.0, 10.0]`, exact length $L$ per protein, no extra keys or self-reported scores).
