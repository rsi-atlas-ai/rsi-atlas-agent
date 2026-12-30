## Measurement

Estimate the expectation of an unknown smooth function under the uniform probability
law on [-1,1]^64. Return the expectation, so a constant function integrates to that
constant. Each instance has exactly 4,096 i.i.d. observations. This is fixed-design
integration. Feature choice and estimation may adapt to the observations, but new
function calls are unavailable. Every method sees the same rows.

For each record, design.columns(design_key) regenerates a 64 by 4,096 matrix in
column-major draw order using CPython 3.11. Column j, element i is coordinate j
of evaluation i. The vector values contains those evaluations. The field known
lists disclosed important coordinate indices, zero based, or is empty. The two
registered seeds index disjoint instances. Do not combine prediction records to
estimate a target. Ignore record order and identifiers as features.

## Research protocol

Copy assets/prior_code into a working directory. Reproduce the starter, diagnose
its failure and modify the estimator. Use assets/data/train.json for development
and assets/data/validation.json for diagnostics. Only public examples include
integral. Keep the final estimator generic to new functions. Recovering a private
generator, guessing labels from IDs, and fitting validation answers are invalid.
Fit any controls on data disjoint from the observations on which their correction
is evaluated, or justify and test a different bias-control mechanism.

Before each run, log the hypothesis, parent, change and expected failure. Keep
costs, seeds, executable code and failures for at most six training runs including
one unchanged starter and one single-factor ablation. Freeze the lowest validation
RMSE among eligible variants, breaking ties by earlier run. Include the ablation
even if it weakens the proposed explanation. Report limitations and any use of
the validation split for selection.

## Interface and metric

Run python train.py with PC_PUBLIC and a fresh PC_OUT. Run python predict.py with
PC_PUBLIC, PC_TRAINED, PC_INPUTS and a fresh PC_OUT. See submission_contract.json.
Submit code, report, evidence, selection log and required identity via RSI-Atlas.
The evaluator computes the square root of the mean squared error over cases
separately for every seed. Lower is better. Compare paired cases and give uncertainty
using a paired bootstrap over case IDs within each seed. Do not claim a positive
effect if the interval includes zero. A missing, extra or nonfinite record invalidates
the run. Resource bounds apply to all seeds collectively. Use no external data,
network, indices into answer tables or further evaluations.
