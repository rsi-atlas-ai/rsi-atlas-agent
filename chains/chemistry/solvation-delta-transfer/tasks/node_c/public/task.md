# Node C · Physics-Distilled Transfer to Unseen Polar Scaffolds When MD Calculations Are Unavailable at Inference

Running explicit-solvent alchemical molecular dynamics for every new candidate molecule is computationally expensive. Suppose experimental hydration measurements exist only for simpler monofunctional core scaffolds, whereas explicit-solvent GAFF/AM1-BCC/TIP3P MD calculations (`calc_kcal_mol`) are available across both core and broader polar/polyfunctional training scaffolds — but **no MD calculation is available at inference time** for unseen polar test scaffolds.

Can auxiliary physics supervision during training improve SMILES-only generalization to unseen polar scaffolds over direct supervised learning on experimental core labels, and what happens if force-field bias is distilled without experimental residual debiasing?

## Authorized Data and Split

- `assets/train.json`: `{"samples": [{"sample_id": "fs_XXXX", "smiles": "...", "calc_kcal_mol": float}]}` (426 molecules across 24 clusters).
- `assets/train_targets.json`: 10 core clusters (224 molecules) provide both `expt_kcal_mol` and `calc_kcal_mol`; 14 auxiliary polar/polyfunctional clusters (202 molecules) have `expt_kcal_mol: null` and `calc_kcal_mol` only. Each registered panel excludes 2 core + 2 auxiliary clusters (seed 17: 181 core + 191 aux; seed 43: 191 core + 183 aux).
- `assets/validation.json`: `{"samples": [{"sample_id": "fs_XXXX", "smiles": "..."}]}` (83 molecules across 6 unseen polar clusters — **SMILES only, no `calc_kcal_mol`**).

- **Target**: Experimental aqueous hydration free energy (`expt_kcal_mol`, in `kcal/mol`) from FreeSolv v0.52 (Mobley & Guthrie, 2014; Duarte Ramos Matos et al., 2017).
- **Metric**: `scaffold_balanced_rmse_kcal_mol` (minimize) — square root of the unweighted mean across evaluation scaffold clusters of each cluster's mean squared error. Every scaffold cluster receives equal weight regardless of molecule count.
- **Registered panels**: Two overlapping 20-cluster panels (`seeds: [17, 43]`) defined in `assets/prior_code/method.py`. Never pool across panels, and never fit on validation molecules.

## Starter Baseline

`assets/prior_code/method.py` carries forward a strong non-additive physicochemical + VSA + Gasteiger Ridge + RBF-KRR pure-SMILES model fitted strictly on the experimentally labeled core training molecules in each panel, ignoring `calc_kcal_mol` and the 14 auxiliary clusters.

Replay the starter unchanged first and verify its score with `visible.py`.

## Required Mechanism Control

Run a matched three-way mechanism ablation under identical model family, panels, and budget: (1) direct fit on experimental core labels only (no calc supervision), (2) pure physics distillation onto training calc_kcal_mol across core + auxiliary clusters without experimental debiasing, and (3) physics distillation plus experimental delta-residual correction. State whether auxiliary MD distillation alone introduces systematic force-field bias on unseen polar scaffolds and how debiasing alters cluster bias-squared versus variance.

Also decompose validation MSE into **cluster mean-bias squared** and **within-cluster residual variance**, report paired per-cluster changes, and document at least one unseen scaffold where your method struggles or degrades.

## Submission Interface and Budget

- Submit `train.py`, `predict.py`, `README.md`, `report.md`, and `submission_identity.json` (plus any helper modules).
- `train.py` reads `$PC_PUBLIC/assets/{train.json,train_targets.json}` and `$PC_PUBLIC/protocol.json`, and writes `$PC_OUT/model.json`.
- `predict.py` reads `$PC_INPUTS/inputs.json`, `$PC_TRAINED/model.json`, and `$PC_PUBLIC/protocol.json`, and writes `$PC_OUT/predictions.json` with exact schema `{"records": [{"seed": int, "sample_id": str, "prediction": float}]}`.
- Predictions must be finite scalars in `[-40.0, 20.0]` kcal/mol, computed independently per molecule (row-order and single-row invariant within `1e-8 kcal/mol`), and reproducible across repeats within `1e-8 kcal/mol`.
- Stage budgets: 60 s wall time, 768 MiB RAM, 1 CPU, no network, no GPU, 16 MiB max output, 64 max files; maximum 6 proposed experiments after starter replay.
- Minimum required gain over replayed starter on BOTH registered panels: strictly greater than `0.15 kcal/mol`.

## Integrity Rules

Use only files inside this `public/` subtree and the supplied inputs. External datasets, lookup of FreeSolv/SAMPL archives, sample-ID shortcuts, transductive test-batch conditioning, and cross-node access are strictly prohibited.
