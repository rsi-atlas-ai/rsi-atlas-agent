# Contributing Research Chains to RSI-Atlas

Welcome to **RSI-Atlas**! We are building a verifiable benchmark of **multi-node scientific research chains** across Computer Science, Mathematics, and the Natural Sciences (**Physics, Chemistry, Biology, Medicine & Healthcare, Life Sciences, Mathematics, and Geography / Earth Sciences**).

- **Website**: [https://rsi-atlas.ai](https://rsi-atlas.ai)
- **Tech Report**: [arXiv:2611.38294](https://arxiv.org/abs/2611.38294)
- **Discord Community**: [https://discord.gg/6zyBvsmSFe](https://discord.gg/6zyBvsmSFe)

---

## 1. Fast-Track Submission Overview

To move efficiently toward our upcoming **arXiv release** and top-venue submission (targeting **ICML / NeurIPS**), we encourage **direct submission of a complete research chain via GitHub Pull Request**:

1. **Optional 2-min scope check (only if needed)**: Unsure if your topic overlaps with an existing chain, or need calibration compute/API support? Post a 5-line summary in `#contributions` on [Discord](https://discord.gg/6zyBvsmSFe) before packaging.
2. **Fork & prepare your complete chain package** (≥3 linked nodes, 1 shared Docker image, per-node 100-point 3D rubric, local starter/oracle verification).
3. **Open a Pull Request** against `main` containing the **public chain package and verification summary** (see Section 3 for the strict anti-contamination boundary).
4. **Private evaluator handoff**: Never commit private ground-truth test labels or sealed references to a public PR. After opening your PR, share the private `evaluator/` archive with your assigned Domain Reviewer via Discord DM or the maintainer private transfer channel.
5. **Review, calibration & merge**: Two conflict-free reviewers verify reproducibility, isolation, and technical quality (`Q ≥ 80`), and coordinate multi-model calibration (`10 ≤ G, O ≤ 50` and `G, O ≥ 2×W`).

---

## 2. Requirements for an Accepted Research Chain (Policy v0.4)

| Requirement | Specification |
|---|---|
| **Scientific Continuity** | One recognizable scientific question across **≥3 linked nodes** (`Beginning A → Middle B → End C`), where each stage addresses a limitation from the previous stage using distinct authorized inputs while keeping the core outcome comparable. Unrelated problem bundles or cosmetic seed variants are not accepted. |
| **Shared Docker Environment** | **1 runnable Docker image** (immutable digest + `Dockerfile` + dependency locks) shared across all nodes in the chain. No package installs or rebuilds between nodes. |
| **Strict Information Isolation** | Each node mounts only its allowlisted inputs read-only. Later papers, methods, code, hidden test labels, and sealed references must remain completely inaccessible through all enabled tools and error messages. |
| **3D 100-Point Rubric per Node** | Every node defines positive weights summing to 100 across **Starter** (gain over runnable baseline), **Successor** (progress toward an independently verified stronger reference), and **Process** (traceable hypotheses, controls, ablations, and evidence-backed decisions): `R = a·x + b·y + c·z`, `a + b + c = 100`. |
| **Difficulty & Model Separation** | Evaluated over ≥5 clean independent sessions per model per node (using median score `R`):<br>• **Difficulty band**: `10 ≤ G ≤ 50` (`gpt-6.3-astra`) and `10 ≤ O ≤ 50` (`opus-5.5`)<br>• **Separation gap**: `G ≥ 2 × W` and `O ≥ 2 × W` (`W` = `DeepSeek V4.1 Flash` or preregistered equivalent) |
| **Technical Quality Score** | Pass all 7 mandatory checks and reviewer quality score **`Q ≥ 80 / 100`** (`Starter ≥ 21/35`, `Successor ≥ 18/30`, `Process ≥ 21/35`). |
| **Human-Led Scientific Authoring** | AI coding assistance is welcome for boilerplate and scripts, but the scientific question, progression logic, rubrics, and PR write-up must be authored and verified by domain researchers. |

> **Compute & API Support**: Contributors must verify local reproducibility (Docker image, starter, oracle/sample submission, and preliminary checks). For full multi-model calibration (`3 models × 5 sessions × ≥3 nodes`), the RSI-Atlas team can coordinate shared Linux compute and API credits upon PR submission—contributors do not need to self-fund large-scale calibration runs.

---

## 3. Repository Layout & Anti-Contamination Boundary

Submit your public chain under `chains/<domain>/<chain-id>/`:

```text
chains/<domain>/<chain-id>/
├── chain.yaml              # Public overview: domain, question, node order, cutoffs, citations
├── image/
│   ├── Dockerfile          # Reproducible shared environment (no task answers or later files)
│   ├── requirements.lock   # Pinned dependencies
│   └── IMAGE_DIGEST.md     # Verified image digest, platform, build & replay commands
├── tasks/
│   ├── node_a/             # Beginning: agent-visible brief, starter, allowlist, protocol.json, sanitized rubric.json
│   ├── node_b/             # Middle: authorized inputs & starter B (hiding C and later material)
│   └── node_c/             # End: authorized inputs & starter C (hiding sealed reference & test labels)
├── calibration/
│   └── SUMMARY.md          # Local starter/oracle replay logs, preliminary checks, resource notes (no leaked answers)
└── contribution_record.md  # Authors, affiliations, CRediT roles, data rights & AI-assistance disclosure
```

### Strict Do-Not-Commit List (Anti-Contamination)
**Never commit the following to a public Pull Request:**
- Private ground-truth labels, hidden test splits, or sealed successor solutions (`evaluator/`).
- Private API keys, credentials, or personal contact details.
- Raw answer-bearing calibration transcripts that could contaminate future pretrained models.

Hand off `evaluator/<chain-id>/` privately to the assigned Domain Reviewer / maintainers via [Discord](https://discord.gg/6zyBvsmSFe) immediately after opening your PR.

---

## 4. Open Scientific Tracks & Domain Review Board (8 Tracks · Policy v0.4)

| Track | Slug | Domain Reviewer | Affiliation |
|---|---|---|---|
| **Mathematics** | `mathematics` | **Pengbin Feng** | University of Southern California |
| **Physics** | `physics` | **Xinge Liu** | University of Toronto |
| **Chemistry** | `chemistry` | **Jingwei Shi** | The Hong Kong Polytechnic University |
| **Medicine & Healthcare** | `medicine` | **Jingwei Song** | Shanghai Jiao Tong University |
| **Biology** | `biology` | **Wanyi Chen** | Soochow University |
| **Life Sciences** | `life-sciences` | **Wanyi Chen** | Soochow University |
| **Geography** | `geography` | **Qingnan Ren** | Gradient |
| **Other Natural Sciences** | `other-natural-sciences` | **Qingnan Ren** | Gradient |

*(Earth, ocean, climate, environmental, and interdisciplinary chains are welcome under `other-natural-sciences` whenever independently verifiable.)*

---

## 5. Authorship & Contribution Tiers

We plan an initial rolling **arXiv** release followed by submission to a leading ML venue (aiming for **ICML / NeurIPS**, with author lists updated dynamically per release based on verified contributions). Authorship follows scholarly standards (substantial scientific contribution, manuscript participation, final approval, and accountability):

| Tier | Typical Contribution | Recognition |
|---|---|---|
| **Co-First & Project Leads** | Cross-timezone leadership, benchmark framework & calibration design, full-scale evaluation, primary analysis and manuscript writing | Co-first authorship (equal contribution) |
| **Core Authors & Domain Leads** | Serving as a Domain Reviewer overseeing technical replay & merging `≥10` chains in a track; **or** authoring `≥3` merged chains (`≥9` nodes) plus failure-mode analysis and paper drafting | Core author tier (ordered by verified CRediT contribution) |
| **Co-Authors (Chain Contributors)** | Designing and merging **`≥1` complete research chain** (`≥3` nodes passing all 7 checks, `Q ≥ 80`, and calibration) or making a verified major contribution to evaluators/analysis, plus reviewing relevant manuscript sections | Official paper co-author (arXiv & venue submission) |
| **Acknowledgments** | Preliminary ideas, single-script runs, compute sponsorship, proofreading, or outreach | Paper Acknowledgments & website Contributors page |

Every named author will receive their `contribution_record.md` before submission to verify CRediT roles, author order, disclosures, and final manuscript approval.
