# Visible Starter Calibration Summary

This document records the public, local-Docker starter replay calibration captured in [`visible.json`](visible.json) on the public development (`validation.json`) splits of `protein-bfactor-interface`. No private test inputs, hidden labels, or sealed reference metrics appear here.

## Runtime & Container Isolation
- **Docker image tag**: `protein-bfactor:v1`
- **Pinned image ID**: `sha256:2ac2ea36ac5060bbb0efc769f82e9c3f1e26da1864d67991d1b9551a1a4c39cc` (`matches_pinned_identity: true`)
- **Platform**: `linux/amd64`, CPU-only (`python:3.12-slim-bookworm`, `numpy==2.3.5`, `scipy==1.16.3`)
- **Execution flags**: `--network=none --read-only --cap-drop=ALL --security-opt=no-new-privileges --user=65534:65534 --cpus=1 --memory=768m --memory-swap=768m --pids-limit=128 --tmpfs /tmp:rw,nosuid,size=64m`
- **Command**: `python3 replay.py all --write-calibration`

## Visible Starter Replay (`validation.json`, 40 Proteins per Node)

Metric: `protein_balanced_rmse_z` (`direction: minimize`, unit: `z-score`, `replay_tolerance: 1e-8`). Each node was executed twice end-to-end (`train.py` -> `predict.py` -> `visible.py`) in fresh isolated containers.

| Node | Stage | Dev Proteins | Seed 17 RMSE (z) | Seed 43 RMSE (z) | Repeat Drift | Train SHA-256 (prefix) | Predictions SHA-256 (prefix) | Typical Train / Predict / Judge Wall Time (s) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `node_a` | `beginning` | 40 | `0.767249` | `0.767359` | `0.0` (exact) | `e284f381a44f` | `d18b9c67bc8e` | `1.66` / `1.39` / `1.27` |
| `node_b` | `middle` | 40 | `0.817520` | `0.818148` | `0.0` (exact) | `c49cb9c94b54` | `76a981ebdd67` | `1.53` / `1.38` / `1.25` |
| `node_c` | `frontier` | 40 | `0.789562` | `0.789432` | `0.0` (exact) | `097a23dafcf8` | `f3d97965873a` | `1.60` / `1.45` / `1.58` |

## Verification & Negative-Case Suite
- `python3 replay.py all --verify-only`: verifies every public file SHA-256 against `tasks/node_{a,b,c}/allowlist.json`, enforces the `< 10 MiB` per-file ceiling, confirms zero symlinks, zero private protocol leakage, and zero RCSB `cluster_30` or `pdb_id` overlap across splits and across all three nodes.
- `python3 -B -m unittest -v test_chain`: verifies allowlists/splits, starter determinism, training & inference row-order invariance, single-row inference invariance (`<= 1e-12`), `compare.py` structural-region diagnostics, and rejection of 16 malformed negative submission payloads (forged self-reported score, missing/non-list `records`, duplicate JSON key, extra record key, boolean/float/unknown/missing seed, duplicate/missing sample, wrong residue vector length, `NaN`, `Infinity`, boolean entry, and out-of-range `> 10.0` z-score).

## Private Evaluation Boundary
Hidden test inputs, hidden labels, the independent private evaluator, sealed reference implementations, and private Stage-9 calibration artifacts are maintained strictly outside this public repository and delivered separately to track reviewers.
