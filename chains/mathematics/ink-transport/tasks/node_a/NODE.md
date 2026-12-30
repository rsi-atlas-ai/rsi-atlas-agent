# Spectral curvature of transport scaling

In addition to minimizing latency, supply the response observables below.
Deployment includes 9 independent probes. Each has a positive 64 by 64
matrix P of total mass one. Write a,b for its row and column sums.
Scale(K,r,c) denotes the unique matrix diag(u) K diag(v) with row sums r
and column sums c. Products inside exp and kernel tilts are elementwise.
All derivatives below are evaluated at zero and are derivatives, not
Taylor coefficients. Compute the response of the exactly balanced
matrix, not that of a finite iteration or a branch decision.
Inputs are JSON numbers in double precision. Use NumPy only.
For each probe (P,D,f), let Z(x)=Scale(P*exp(xD),a,b) and
Q(x)=diag(a)^(-1/2) Z(x) diag(b)^(-1/2). Let lambda(x) be the
second largest eigenvalue of Q(x)^T Q(x), counting the leading 1.
This is a local contraction diagnostic for ordinary full sweeps.
Let z(x) be its unit eigenvector, L=log(1-lambda), and
J=(f^T z)^2 for the supplied fixed 64-vector f. The eigenvalue
is simple. Return [L'(0), L''(0), J''(0)].
Explain why the last response does not depend on the eigenvector sign
and how the contraction diagnostic relates to the accelerated experiment.

The prediction input PC_INPUTS/inputs.json has node and probes (list).
Output predictions.json with exactly node, policy and responses.
responses must be a list in probe order of finite numeric lists.
A probe passes only when every component has absolute error at most
1e-6 * (1+abs(truth)). Every three consecutive probes belong to
one scoring seed (11,29,47 in order). A seed is certified if all
three pass. The fixed policy must be selected on validation before
seeing probes. Do not modify it at prediction. Responses are computed
separately in predict.py; no probe-specific public/policy searches.
Missing or wrong response values earn no certification on the affected
seeds. The starter omits all responses as an uncertified control.
Public worked input/output pairs are at assets/data/examples.json.

Inputs: epsilon in [0.013,0.026],
floor 0.4, diagonal weights in [0.8,1.25], 0 modes.
Each hidden seed has 18 new pairs.
Measure the expected latency of a synchronous batch of 3 distinct pairs
sampled uniformly without replacement within one seed. Each lane runs
independently; the slowest pair determines batch sweeps. Average over all
subsets exactly, including terminal checks. No simulated hardware timing.
The deployment width is three lanes for balance alone, two for responses.
Report per-seed latency, individual mean and slowest pair; distinguish
throughput from latency. In your ablation change one scalar or toggle
one mechanism, not two independently tunable coefficients at once.
Precommit to selecting the lowest arithmetic mean validation latency
across all three seeds among R0 through R4 valid on both splits, breaking
exact ties by earlier round. Include the ablation. Report any failures.

Method context: [Cuturi (2013)](https://arxiv.org/abs/1306.0895) supplies
the entropy-regularized scaling formulation. [Thibault et al.](https://arxiv.org/abs/1711.01851)
motivate relaxation but relax individual updates rather than this full sweep.
The inertia follows the heavy-ball principle of [Polyak (1964)](https://doi.org/10.1016/0041-5553(64)90137-5).
No global convergence rate is assumed for this composite map.
