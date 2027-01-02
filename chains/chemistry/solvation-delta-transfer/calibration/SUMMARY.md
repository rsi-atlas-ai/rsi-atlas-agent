# Verification Scope and Public Calibration Summary

The [public development receipts](visible.json) record two independent offline Docker runs of each public starter (`tasks/node_{a,b,c}/public/assets/prior_code/`) inside the pinned container image `solvation-delta:v1` (`sha256:7fc8e4ad7539c4f994c85cf907038dfe4033b78b7409491c375423fd8ab2180d`). Training, inference, and development scoring (`visible.py`) execute in separate read-only, non-root, `--network=none` containers (`1 CPU`, `768 MiB RAM`, `60 s` budget).

## Recorded Public Starter Development Performance

Metric: `scaffold_balanced_rmse_kcal_mol` (minimize; equal weight per unseen chemical scaffold cluster).

| Node | Evaluation Regime | Authorized Inputs | Dev Clusters / Molecules | Starter Dev RMSE (Seed 17 / Seed 43) | Min Gain Threshold |
|---|---|---|---:|---:|---:|
| A (`beginning`) | Diverse general scaffolds | SMILES only | 8 / 119 | 2.08015 / 2.20770 kcal/mol | > 0.25 kcal/mol |
| B (`middle`) | Polar / polyfunctional shift | SMILES + MD `calc_kcal_mol` | 6 / 83 | 1.39872 / 1.37146 kcal/mol | > 0.12 kcal/mol |
| C (`frontier`) | Partial-physics transfer | Train `calc` aux; Test SMILES only | 6 / 83 | 2.77860 / 2.71330 kcal/mol | > 0.15 kcal/mol |

Compare methods **within** a row. Nodes B and C evaluate on the 6-cluster polar/polyfunctional validation shift, whereas Node A spans all 8 general + polar validation clusters.

## What Was Verified Locally

1. **Deterministic Containerized Replay**: Two independent Docker runs of every public starter (and of each sealed private reference in the separate reviewer package) produced byte-identical `model.json` and `predictions.json` SHA-256 digests (`0.0 kcal/mol` drift, strictly within the `1e-8 kcal/mol` tolerance).
2. **Prediction Independence**: Row-order reversal and single-molecule inference replays agreed within `1e-8 kcal/mol` (measured `0.0` drift across all nodes).
3. **Contract & Negative-Input Enforcement**: Fourteen malformed submission cases (missing seed, missing sample, duplicate record, unknown sample ID, unregistered seed, boolean seed, boolean prediction, `NaN`, `Inf`, out-of-range high/low, forged top-level score, extra record field, duplicate JSON key) were rejected by both public `visible.py` and the private independent evaluator, and unequal cluster-size fixtures confirmed equal cluster weighting.
4. **Structural & Reference-Gap Validation**: All three private Stage-9 task bundles passed `python3 -m rsi_atlas validate-task` with `status=structurally_valid` and `reference_gap_qualified=true` on both registered panels (`seeds: [17, 43]`).

## Scope Limits and Open Review Items

- Each solver receives a budget of **6 proposed fits** after replaying the public starter (including failed trials and required mechanism controls; both registered seeds count as one experiment).
- Public development comparison via [compare.py](../compare.py) provides 20,000-draw paired cluster-block bootstrap intervals and exact MSE decomposition into cluster mean-bias² and within-cluster residual variance. Because development splits contain 6–8 clusters, intervals should be interpreted conservatively alongside per-cluster error profiles.
- These local checks verify engineering integrity, determinism, and reference-gap qualification only. Formal multi-model calibration, independent human scientific review, and benchmark acceptance remain open to the RSI-Atlas maintainers.
