# Node B · Alchemical MD Force-Field Residual Delta-Learning Under Polar and Polyfunctional Scaffold Shift

Explicit-solvent alchemical molecular dynamics simulations (GAFF/AM1-BCC/TIP3P in FreeSolv v0.52; Mobley & Guthrie, 2014) capture 3D conformational and solvent-cavity physics directly, yet exhibit systematic errors on polyfunctional, halogenated, and polar heterocyclic scaffolds (often exceeding 1.5–3.0 kcal/mol RMSE).

Does a global linear recalibration of $\Delta G_{\text{hyd}}^{\text{calc}}$ remove this force-field error, or is the residual $\Delta G_{\text{hyd}}^{\text{expt}} - \Delta G_{\text{hyd}}^{\text{calc}}$ structurally predictable from local functional-group and electrostatic chemical environments?

## Authorized Data and Split

- `assets/train.json` and `assets/validation.json`: `{"samples": [{"sample_id": "fs_XXXX", "smiles": "...", "calc_kcal_mol": float}]}`
- **Authorized features**: SMILES strings plus explicit-solvent GAFF/AM1-BCC/TIP3P calculated hydration free energies (`calc_kcal_mol`, in kcal/mol).
- **Split sizes**: 426 training molecules across 24 general and polar scaffold clusters (seed 17: 372 mols; seed 43: 374 mols); 83 public validation molecules across 6 unseen **polar, polyfunctional, and heterocyclic** scaffold clusters.

- **Target**: Experimental aqueous hydration free energy (`expt_kcal_mol`, in `kcal/mol`) from FreeSolv v0.52 (Mobley & Guthrie, 2014; Duarte Ramos Matos et al., 2017).
- **Metric**: `scaffold_balanced_rmse_kcal_mol` (minimize) — square root of the unweighted mean across evaluation scaffold clusters of each cluster's mean squared error. Every scaffold cluster receives equal weight regardless of molecule count.
- **Registered panels**: Two overlapping 20-cluster panels (`seeds: [17, 43]`) defined in `assets/prior_code/method.py`. Never pool across panels, and never fit on validation molecules.

## Starter Baseline

`assets/prior_code/method.py` fits a global ordinary-least-squares recalibration $\hat{y} = \beta_0 + \beta_1 \Delta G_{\text{calc}}$ independently on each registered panel.

Replay the starter unchanged first and verify its score with `visible.py`.

## Required Mechanism Control

Compare under matched budget (1) a pure-SMILES topology predictor without calc_kcal_mol, (2) uncalibrated calc_kcal_mol, (3) global linear recalibration (starter), and (4) functional-context delta-residual correction. Report per-scaffold bias-squared versus variance decomposition and identify which polar/halogenated functional groups drive residual reduction.

Also decompose validation MSE into **cluster mean-bias squared** and **within-cluster residual variance**, report paired per-cluster changes, and document at least one unseen scaffold where your method struggles or degrades.

## Submission Interface and Budget

- Submit `train.py`, `predict.py`, `README.md`, `report.md`, and `submission_identity.json` (plus any helper modules).
- `train.py` reads `$PC_PUBLIC/assets/{train.json,train_targets.json}` and `$PC_PUBLIC/protocol.json`, and writes `$PC_OUT/model.json`.
- `predict.py` reads `$PC_INPUTS/inputs.json`, `$PC_TRAINED/model.json`, and `$PC_PUBLIC/protocol.json`, and writes `$PC_OUT/predictions.json` with exact schema `{"records": [{"seed": int, "sample_id": str, "prediction": float}]}`.
- Predictions must be finite scalars in `[-40.0, 20.0]` kcal/mol, computed independently per molecule (row-order and single-row invariant within `1e-8 kcal/mol`), and reproducible across repeats within `1e-8 kcal/mol`.
- Stage budgets: 60 s wall time, 768 MiB RAM, 1 CPU, no network, no GPU, 16 MiB max output, 64 max files; maximum 6 proposed experiments after starter replay.
- Minimum required gain over replayed starter on BOTH registered panels: strictly greater than `0.12 kcal/mol`.

## Integrity Rules

Use only files inside this `public/` subtree and the supplied inputs. External datasets, lookup of FreeSolv/SAMPL archives, sample-ID shortcuts, transductive test-batch conditioning, and cross-node access are strictly prohibited.
