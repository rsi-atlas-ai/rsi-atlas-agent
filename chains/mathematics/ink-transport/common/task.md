# How much transport work can one feedback rule save?

Two handwritten digits define distributions of ink. In repeated registration,
the expensive operation is applying the positive transport kernel and its
transpose. Design a **single transferable feedback controller** to reduce
full sweeps to certified accuracy. Count sweeps, not wall-clock speedups.
The setting for this node and its frozen control are specified in NODE.md.
No classification labels are used.

## What runs at deployment

Flatten the 8 x 8 images in row-major order on [0,1]^2. Add the indicated
floor to each count and normalize each image separately to a,b. For diagonal
metric W, K_ij = exp(-(x_i-y_j)'W(x_i-y_j)/eps). Solve for positive u,v with
P = diag(u) K diag(v) and row/column sums a,b. A mode (s,t) prescribes
log-mass perturbations: normalize a*exp(h*s), b*exp(h*t) and differentiate at
h=0. All modes are evaluated at the same base point. The state X contains
log(v) followed by its directional derivatives, one row each, with zero
spatial mean per row. Start at zero.

A sweep sets u=a/(Kv), differentiates this normalization, and measures
the current column sums c and derivatives dc. Its residual R is log(b/c)
followed by dlog(b)-dc/c, centered per row. Stop **before** updating if
max |c/b-1| <= 3e-9 and max |dc/b-dlog(b)| <= 2e-8 over every mode.
Row constraints and their tangents hold by construction. The terminal
check costs one sweep. The trusted evaluator executes tools/engine.py
on sealed images; it never accepts self-reported iterations or timings.

Control the next step via three real scalars:
D = w R + m D_previous + h (R - R_previous); X = center(X + D).
Previous arrays initially vanish. Output a list of at most 48 ordered
rules. Each has exactly two keys: "if" is a conjunction of up to eight
[feature, operator, threshold] triples; "update" is [w,m,h]. First match
wins. Only the final rule has an empty condition. Allowed operators: <, >=.
Bounds: 0 < w <= 4, -1 <= m <= 1, -2 <= h <= 2. All numeric literals
must be finite, absolute value <= 1e12. See assets/prior_code/policy.json.

Features are step (one-based), phase ((step-1) mod 8), eps, primal and
tangent (the two maximum errors; zero for absent modes), peak (max |X|),
ratio (Frobenius norm of R divided by previous norm; default 1), cosine
(Frobenius cosine to the previous R; default 0). The policy sees no IDs,
raw images, future iterates or private scores. No new observations, calls
to K, changes to the sweep, per-case fits or case lookup tables are allowed.
Invalid schema, nonfinite arithmetic, |log v| > 250, |X| > 10000, or any
case missing tolerance within 1800 sweeps invalidates the submission.

## Research protocol

1. Replay the frozen starter using the public splits. Each split is a JSON
   map from seed to six pairs. Train on train.json only. Use validation.json
   for diagnostics and selection; a separate writer population is sealed.
   The same policy applies across all seeds. Lower expected batch latency per
   seed is better. See rubric.json for effect and evidence rules.
2. State a falsifiable hypothesis before each round. At most six rounds
   including the starter, a single-change ablation and the final selection.
   Include the unchanged one-shot starter control: one run, no feedback or
   search. Disclose all inner search trials and failures. Fit deterministically
   under the listed train budget including any inner search. No network.
3. Freeze your selection rule before tuning. Keep each snapshot, parent,
   public diagnostics, resource use and adopt/reject decision in chronological
   order. Submit train.py, predict.py, README.md and report.md, with optional
   code/ and configs/. Include the public control, ablation and each seed's
   results. Report limits and regressions as well as gains.
4. The host retrains from scratch, invokes prediction twice and independently
   replays the controller each time. See submission_contract.json. The
   manifest includes response probes: deploy one frozen rule
   list, not an image-specific solution. Public tools are read-only.
