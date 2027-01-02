# Visible Starter Calibration Summary

All numbers below come from two independent fresh offline Docker runs of the public starter (`assets/prior_code/`) on each node's **public development split** using the pinned container image (`sha256:0f8dd9e84dbbeb713cff232cc3fa36c1cab47a95b43b393dbcd14092d88e14a0`). No hidden evaluation inputs, private targets, or sealed reference scores are reported here.

| Node | Cohort & Authorized Inputs | Dev Episodes / Sites | Panel 17 RMSE (mV) | Panel 43 RMSE (mV) | Replay Drift |
|---|---|---:|---:|---:|---:|
| `node_a` | `NORM` (`I, II, V2`) | 81 / 8 | `0.15074` | `0.15305` | `0.0` (bit-exact) |
| `node_b` | `MI/CD/HYP/STTC` (`I, II, V2`) | 97 / 8 | `0.20035` | `0.19986` | `0.0` (bit-exact) |
| `node_c` | Mixed + Drift, Unseen Devices (`I, II`) | 75 / 5 | `0.34321` | `0.34371` | `0.0` (bit-exact) |

## Verification Notes

- Every run executed with `--network=none --read-only --cap-drop=ALL --security-opt=no-new-privileges --user=65534:65534 --cpus=1 --memory=768m --memory-swap=768m --pids-limit=128`.
- Repeat 1 and Repeat 2 produced bit-identical `model.json` and `predictions.json` SHA-256 digests on all three nodes (recorded in `calibration/visible.json`).
- Replay locally with:
  ```bash
  python3 replay.py all --verify-only
  python3 replay.py all --require-recorded-image
  ```
