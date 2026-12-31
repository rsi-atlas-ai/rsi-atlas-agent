# River Rise

How much can recent gauge height alone reduce three-hour stage-change error across a full seasonal cycle after winter-only fitting? This controlled methods study uses one response, the same forecast times and a fixed CPU budget. Each stage discloses more of the preceding hydrograph. Every later starter reproduces the preceding reference on the registered observations. Method cards distinguish source ideas from local adaptations. No paper-to-paper code inheritance is asserted.

| Cut | Position | Past context | Sampling | Starter development MAE (mm) |
|---|---|---:|---:|---:|
| A | Beginning | 3 h | 60 min | 26.151 |
| B | Middle | 24 h | 60 min | 23.046 |
| C | Frontier | 24 h | 15 min | 21.374 |

## Observation design

89-day winter windows from January 1 at noon UTC in 2022 and 2023 for training and in 2024 for development. The evaluation spans four 89-day periods starting in April, July and October 2025 and January 2026. The training set contains 17,316 examples. The 836 development examples and the held-out examples use 30-hour spacing, so their 27-hour target and context windows do not overlap within a gauge. Weather and basin dependence can persist longer. Training starts are three hours apart and overlap. Selection requires the same complete 24-hour context and a valid three-hour target for all nodes, including the shorter visible view. Each row predicts the signed stage difference relative to the present. These historical comparisons do not validate live flood warnings.

A preceding winter-only study showed that an unrestricted local fit could lose substantially at one gauge. The current seasonal design kept that result and registered its revised first step before collecting a fresh panel. It assesses how fixed winter fits transfer across seasons.

## Replay and isolation

See [chain.yaml](chain.yaml), [build instructions](image/README.md), [starter logs](calibration/README.md), [data permissions](LICENSES.md) and the [contribution record](contribution_record.md). Use only one isolated workspace for a given session. The chain is an operator package. Later starting methods disclose information that earlier sessions must never receive. Do not distribute the entire tree as a participant workspace. Block network access during fitting and prediction. Public historical observations could otherwise be matched to external records.

From the chain root, after building the image, run each supplied starter in its own clean job.

```bash
python3 -B tasks/node_a/tools/smoke.py --out /tmp/river-a-check
python3 -B tasks/node_b/tools/smoke.py --out /tmp/river-b-check
python3 -B tasks/node_c/tools/smoke.py --out /tmp/river-c-check
```

The designated evaluator alone receives held-out queries, labels, reference programs, experimental history and stress checks. The local rubric uses 35 points for passing the starter, 30 for reference attainment and 35 for research evidence. This is a submission candidate for independent review. No benchmark admission, difficulty calibration or authorship is claimed.
