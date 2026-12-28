## Research Chain Submission

### 1. Chain Identity
- **Chain ID** (`kebab-case`): 
- **Primary Track**: <!-- Physics / Chemistry / Biology / Medicine / Life Sciences / Mathematics / Geography / Other Natural Science -->
- **Number of Linked Nodes**: <!-- Minimum 3: Beginning, Middle, End -->
- **Core Scientific Question (1–2 sentences)**: 
- **Contributors & Affiliations** (GitHub handles): 
- **Discord Handle** (for private `evaluator/` handoff & review coordination): 

---

### 2. Node Progression & 100-Point 3D Rubric Summary

| Node ID | Position | New Evidence / Constraint vs. Previous Node | Starter (pts) | Successor (pts) | Process (pts) | Total |
|---|---|---|---:|---:|---:|---:|
| `node_a` | Beginning | Starting baseline & initial bottleneck | | | | 100 |
| `node_b` | Middle | | | | | 100 |
| `node_c` | End | | | | | 100 |

---

### 3. Shared Environment & Reproducibility
- **Shared Docker Image Reference / Digest**: 
- **Target Platform & Hardware**: <!-- e.g., linux/amd64, CPU-only (4 vCPU, 8 GB RAM) or 1x GPU -->
- **Starter & Sample Submission Replay Verified Locally?**: <!-- Yes / No + brief runtime note -->
- **Calibration Status**:
  - [ ] Preliminary local verification completed (starter + oracle/sample replay)
  - [ ] Requesting RSI-Atlas shared Linux compute / API support for full 45-session calibration (`gpt-6.3-astra`, `opus-5.5`, `DeepSeek V4.1 Flash`)
  - [ ] Full 5-session calibration already completed (summary attached in `calibration/SUMMARY.md`)

---

### 4. Mandatory Pre-Submit Checklist (Policy v0.4)
- [ ] **Scientific continuity**: All ≥3 nodes investigate the same core question with source-backed, linked limitations (not unrelated problems or seed variants).
- [ ] **Single shared image**: All nodes run from the exact same verified Docker image without rebuilding or installing packages between nodes.
- [ ] **Strict information isolation**: Each node's public package contains only allowlisted inputs and hides all later methods, papers, and hidden references.
- [ ] **Anti-contamination check (CRITICAL)**: **No** private ground-truth test labels, hidden `evaluator/` scripts, sealed answers, or API keys are committed in this public PR.
- [ ] **Private evaluator ready**: I am ready to hand off `evaluator/<chain-id>/` privately to the assigned Domain Reviewer via Discord (`https://discord.gg/6zyBvsmSFe`).
- [ ] **Rights & attribution**: Data licenses/permissions are verified, and `contribution_record.md` documents individual CRediT roles and any AI-assisted tooling used.
