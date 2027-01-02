# Aqueous Solvation Free Energy Transfer Across Scaffolds (`solvation-delta-transfer`)

Why do additive functional-group models and classical explicit-solvent molecular dynamics force fields systematically mispredict experimental aqueous hydration free energies ($\Delta G_{\text{hyd}}^{\text{expt}}$, in kcal/mol) on polyfunctional and unseen molecular scaffolds — and how well can physics-grounded residual models transfer when force-field calculations become unavailable at inference time?

This Chemistry research chain builds on the open experimental and alchemical molecular dynamics benchmark **FreeSolv v0.52** ([Mobley & Guthrie, 2014](https://doi.org/10.1007/s10822-014-9747-x); [Duarte Ramos Matos et al., 2017](https://doi.org/10.1021/acs.jced.7b00104); 642 neutral organic molecules, explicit-solvent GAFF/AM1-BCC/TIP3P). All three linked nodes share the same physical target (`expt_kcal_mol` in kcal/mol), the same equal-cluster metric (`scaffold_balanced_rmse_kcal_mol`, minimize), the same 39 deterministic chemical scaffold clusters partitioned with zero molecule or cluster overlap across train / development / reserved test, and the same two paired 20-cluster training panels (`seeds: [17, 43]`).

| Task | Scientific Regime | Authorized Inputs | Train / Dev Clusters (Molecules) | Starter Dev RMSE (kcal/mol), panels 17 / 43 |
|---|---|---|---:|---:|
| [A · pure topology](tasks/node_a/public/task.md) | Diverse general scaffolds | SMILES only | 24 (426) / 8 (119) | 2.08015 / 2.20770 |
| [B · MD Δ-learning](tasks/node_b/public/task.md) | Polar / polyfunctional shift | SMILES + MD `calc_kcal_mol` | 24 (426) / 6 (83) | 1.39872 / 1.37146 |
| [C · physics transfer](tasks/node_c/public/task.md) | Budgeted inference (no test MD) | Train `calc` aux; Test SMILES only | 24 (426: 224 core + 202 aux) / 6 (83) | 2.77860 / 2.71330 |

- **Node A (`beginning`)** starts from a 14-feature classical additive atom and H-bond functional-group Ridge QSPR (Cabani et al., 1981; Delaney, 2004). Additive counts fail under aromatic conjugation, intramolecular H-bonding, and dipolar/steric crowding.
- **Node B (`middle`)** supplies explicit-solvent GAFF/AM1-BCC/TIP3P alchemical MD hydration free energies (`calc_kcal_mol`) and shifts evaluation to unseen polar, halogenated, polyfunctional, and heterocyclic scaffolds where force-field partial-charge and polarizability biases peak. The starter fits a global linear recalibration per panel; solvers must test whether functional-group context predicts the structured residual $\Delta G_{\text{expt}} - \Delta G_{\text{calc}}$ and run a matched pure-SMILES control.
- **Node C (`frontier`)** removes `calc_kcal_mol` at validation and test time while supplying experimental `expt_kcal_mol` only on 10 simpler core training clusters (224 molecules) and `calc_kcal_mol`-only auxiliary supervision on 14 polar/polyfunctional training clusters (202 molecules). The starter carries forward a strong non-additive pure-SMILES QSPR fitted solely on experimental core scaffolds. Solvers must compare direct core-only fitting, pure MD distillation, and debiased physics-distilled transfer under a matched model family and budget.

## Replay the Public Starters

Run from this directory with Python 3.11+ and Docker. Building the container image requires registry/PyPI access; all training, prediction, and scoring containers run strictly offline (`--network=none --read-only --user=65534:65534`).

```sh
python3 replay.py all --verify-only
docker build -t solvation-delta:v1 image/
python3 replay.py all
```

Replace `all` with `a`, `b`, or `c` to replay a single node. `replay.py` verifies every public file against `allowlist.json`, validates input schemas and scaffold disjointness, runs isolated `train.py`, `predict.py`, and `visible.py` containers, and checks results against [calibration/visible.json](calibration/visible.json) at tolerance `1e-8 kcal/mol`. See [image/IMAGE_DIGEST.md](image/IMAGE_DIGEST.md) for the exact recorded image digest and hash-locked dependencies.

## Compare Two Development Runs & Run Unit Tests

Give `compare.py` two valid development prediction JSON files for the **same node**:

```sh
python3 -B compare.py b control/predictions.json candidate/predictions.json
python3 -B -m unittest test_chain
```

Positive values favor the candidate. `compare.py` verifies both files with `visible.py`, recomputes `scaffold_balanced_rmse_kcal_mol` independently, runs a 20,000-draw paired cluster-block bootstrap across panels, and decomposes MSE changes cleanly via the exact per-cluster Pythagorean identity into **cluster mean-bias²** (systematic scaffold offset) and **within-cluster residual variance** (intra-scaffold substituent ordering).

## Data Provenance and Split Independence

- **Source**: FreeSolv v0.52 (`SAMPL.csv`, 642 neutral organic molecules, SHA-256 `ab5895d914ee87cb563bd7b9611e869527bba45bec6b014d34dc495a0f9dcb72`, open MIT benchmark dataset).
- **Deterministic scaffold clustering**: Molecules are assigned into 39 non-overlapping chemical scaffold/functional families via RDKit Murcko frameworks and deterministic SMARTS rules. All 24 training clusters (426 molecules), 8 development clusters (119 molecules; 6 polar clusters = 83 molecules for Nodes B & C), and 7 reserved private test clusters (97 molecules; 6 polar clusters = 72 molecules for Nodes B & C) are 100% disjoint in both molecules and clusters, with every development and reserved test cluster containing at least 9 molecules.
- **Paired training panels**: Seeds `17` and `43` each use 20 of the 24 training clusters (83.3%), dropping 4 disjoint balanced clusters per seed (2 core + 2 auxiliary).
- **Anti-contamination**: Reserved private test molecules never appear in any public file. External archive lookup and transductive test-batch conditioning are prohibited.

## Reviewer and Solver Isolation

Give a solver **only** its assigned `tasks/node_x/public/` subtree after verifying its sibling `allowlist.json`. Keep this top-level README, other nodes, git history, and private evaluation materials out of the solver workspace. See [calibration/SUMMARY.md](calibration/SUMMARY.md) and [contribution_record.md](contribution_record.md).
