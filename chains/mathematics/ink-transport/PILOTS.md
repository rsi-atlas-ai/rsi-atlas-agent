# V8.1: retrospective pilot check

One session per model per node, rescored after the original V8 pilots.
The models saw the V8 instructions. The revised weights and stronger
B/C references were selected during development, so the scores below
are not independent calibration medians.

| Node | Model | Probes | Starter /10 | Successor /80 | Process /10 | Total /100 |
|---|---|---:|---:|---:|---:|---:|
| A | Astra | 9/9 | 6.667 | 7.091 | 10 | 23.758 |
| A | Flash | 6/9 | 0 | 0 | 9.5 | 9.500 |
| B | Astra | 9/9 | 10 | 35.812 | 10 | 55.812 |
| B | Flash | 0/9 | 0 | 0 | 9.625 | 9.625 |
| C | Astra | 9/9 | 10 | 29.414 | 10 | 49.414 |
| C | Flash | 0/9 | 6.667 | 2.446 | 9.625 | 18.737 |

Totals use unrounded components. Astra exceeds 50 on B. All three
single-session ratios exceed 2. Opus has not yet been tested.

Astra: `gpt-6.3-astra` (Codex CLI, medium). Flash:
`deepseek-v4.1-flash-1017-h20` (temperature 0, reasoning off).
Each session included a starter replay, four experiments including
an ablation, and final selection with code and report. We retained
the six original submissions and their evidence grades. All six
converged on every pair. Probe accuracy is a separate diagnostic.

## Proposed uniform rubric

For each seed compute the expected maximum sweep count across all
distinct batches from 18 pairs, including terminal residual checks.
Let g = starter work minus submitted work, and d = starter work
minus reference work. Require d > 0.5 on every seed.

- Starter: 10 times the fraction of seeds with g > 0.5.
- Successor: 80 times the mean of clip(g/d, 0, 1) across seeds.
- Process: 4 points for mechanism and verification, 3 for cost and
  baseline, 3 for reproducibility and consistency. Each pair of
  dimensions has eight equally weighted evidence checks.
- Invalid solves, irreproducible submissions or leakage score zero.

Formal calibration requires fresh independent sessions with the
same fixed rubric and references for all three models.
