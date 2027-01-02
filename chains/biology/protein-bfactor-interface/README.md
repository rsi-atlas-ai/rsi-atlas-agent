# `protein-bfactor-interface` — Biology Chain (RCSB PDB Experimental B-Factors)

An **RSI-Atlas** (Policy v0.4) three-node linked scientific research chain studying residue-level protein flexibility from real experimental X-ray diffraction crystal structures in the **RCSB Protein Data Bank** (CC0 1.0 Public Domain).

## Core Scientific Question
*How accurately do packing density and elastic-network physics predict residue-level crystallographic B-factor flexibility across unseen protein folds as structural context progresses from isolated high-resolution monomers (`node_a`) to multi-chain oligomeric interfaces (`node_b`) and moderate-resolution ligand/cofactor-bound active sites (`node_c`)?*

## Unified Outcome, Metric, and Homology Isolation
- **Experimental Source**: Real X-ray diffraction entries from the [RCSB Protein Data Bank](https://www.rcsb.org/) (Berman et al., 2000, *Nucleic Acids Res.*, DOI `10.1093/nar/28.1.235`, CC0 1.0).
- **Target**: Per-residue within-chain standardized experimental C-alpha crystallographic B-factor:
  $$z_i = \frac{B_i - \mu_B}{\sigma_B} \quad (\text{unit: z-score})$$
- **Primary Metric**: `protein_balanced_rmse_z` (`direction: minimize`) — compute residue MSE inside each protein chain, average equally across protein chains so short and long proteins receive equal weight, then take a single square root.
- **Registered Training Panels**: `seeds: [17, 43]`, defining two deterministic overlapping 80% protein-family panels (`64` of `80` training folds per panel, dropping disjoint 16-fold subsets) in `assets/prior_code/method.py`.
- **Strict Homology Disjointness**: All `480` structures across the chain (`160` per node: `80` train, `40` public validation, `40` held-out private test) come from `480` distinct official RCSB 30% sequence-identity MMseqs2 clusters and pass an independent all-pairs sequence audit (`< 28%` ungapped alignment identity and `< 8` shared 5-mers across all splits and across all three nodes).
- **Post-Node Isolation**: Each node exposes one self-contained `tasks/node_*/public/` subtree bound by its own `allowlist.json` SHA-256 manifest. Solvers only see the authorized public subtree of the active node.

## Three-Node Progression (`node_a -> node_b -> node_c`)

| Node | Stage | Structural Regime | Authorized Inputs | Starter Baseline (`assets/prior_code/`) | Mandatory Mechanism Control | Rubric Weights (`Starter / Successor / Process`) | Visible Dev Starter RMSE (`17 / 43`) |
| :--- | :--- | :--- | :--- | :--- | :--- | :---: | :---: |
| [`tasks/node_a`](tasks/node_a/public/task.md) | `beginning` | Isolated high-res monomers (`0.90–1.80 Å`, 1 chain) | `sequence`, `coords`, `resolution_angstrom` | Halle (2002) isotropic $r^{-2}$ WCN | Core / Surface / Termini decomposition + matched single-factor ablation | `15 / 55 / 30` | `0.7672 / 0.7674` |
| [`tasks/node_b`](tasks/node_b/public/task.md) | `middle` | Multi-chain oligomeric complexes (`1.10–2.30 Å`, `>=18` interface residues `<=8 Å`) | `sequence`, `coords`, `partner_coords`, `resolution_angstrom` | Monomer-only WCN (ignores `partner_coords`) | Matched `with` vs `without partner_coords` ablation + Interface (`<=8 Å`) vs Surface vs Core breakdown | `15 / 60 / 25` | `0.8175 / 0.8181` |
| [`tasks/node_c`](tasks/node_c/public/task.md) | `frontier` | Moderate-res monomeric holo-proteins (`2.10–3.00 Å`, bound organic `HETATM` ligand/cofactor) | `sequence`, `coords`, `ligand_coords`, `resolution_angstrom` | Protein-only WCN (ignores `ligand_coords` & resolution) | Matched `with` vs `without ligand_coords` ablation + Active Pocket (`<=6 Å`) vs Distal breakdown | `10 / 60 / 30` | `0.7896 / 0.7894` |

## Repository Layout

```text
chains/biology/protein-bfactor-interface/
├── chain.yaml                   # Chain manifest, unified metric, rubric weights, DOIs
├── README.md                    # This file
├── contribution_record.md       # Contributor record, AI-assistance disclosure, CC0 & literature citations
├── replay.py                    # Public allowlist/split verifier & hardened Docker starter replay
├── compare.py                   # Paired protein-block bootstrap CIs & structural-region error diagnostics
├── test_chain.py                # Unit tests, invariance checks, and 16 malformed negative-case rejections
├── calibration/
│   ├── visible.json             # Local hardened-Docker starter replay log on public validation splits
│   └── SUMMARY.md               # Human-readable public calibration summary
├── image/
│   ├── Dockerfile               # Single shared CPU-only linux/amd64 container (python:3.12-slim-bookworm)
│   ├── requirements.lock        # Hash-locked numpy==2.3.5 & scipy==1.16.3 wheels
│   ├── identity.json            # Pinned base digest & built image ID
│   ├── IMAGE_DIGEST.md          # Build & hardened runtime verification notes
│   └── .dockerignore
└── tasks/
    ├── node_a/                  # allowlist.json + public/{task.md, protocol.json, rubric.json, ...}
    ├── node_b/                  # allowlist.json + public/{task.md, protocol.json, rubric.json, ...}
    └── node_c/                  # allowlist.json + public/{task.md, protocol.json, rubric.json, ...}
```

## Quick Verification & Replay

1. **Verify all allowlists, schemas, file-size limits, and cluster disjointness (no Docker required)**:
   ```sh
   python3 replay.py all --verify-only
   ```
2. **Run unit tests, determinism/invariance checks, and 16 malformed negative-input checks**:
   ```sh
   python3 -B -m unittest -v test_chain
   ```
3. **Build the shared CPU-only image and replay all three visible starters in hardened offline containers**:
   ```sh
   docker build -t protein-bfactor:v1 image/
   python3 replay.py all
   ```
4. **Compare starter vs. candidate (and optional mechanism-control) predictions on validation**:
   ```sh
   python3 compare.py --node node_b --public tasks/node_b/public \
     --starter starter_pred.json --candidate cand_pred.json --ablated no_partner_pred.json
   ```

## Private Evaluation Boundary
Hidden test inputs (`40` unseen protein folds per node), ground-truth test labels, the independent private evaluator, sealed reference solutions, and Stage-9 audit bundles are kept strictly outside this public repository and provided separately to track reviewers.
