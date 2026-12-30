# Transfer under worst-direction reweighting

In addition to minimizing latency, supply the response observables below.
Deployment includes 9 independent probes. Each has a positive 64 by 64
matrix P of total mass one. Write a,b for its row and column sums.
Scale(K,r,c) denotes the unique matrix diag(u) K diag(v) with row sums r
and column sums c. Products inside exp and kernel tilts are elementwise.
All derivatives below are evaluated at zero and are derivatives, not
Taylor coefficients. Compute the response of the exactly balanced
matrix, not that of a finite iteration or a branch decision.
Inputs are JSON numbers in double precision. Use NumPy only.
For each probe (P,D,S,T), S and T have shape (64,6). Let
Z(x)=Scale(P*exp(xD),a,b). At each x, for any vector q in R^6,
rescale Z(x) to normalized marginals a*exp(h S q) and b*exp(h T q)
(normalize each to sum one). Let R(x)q be the h derivative at h=0
of the resulting column log scaling, centered using fixed b.
Let G=S^T (diag(a)-a a^T) S + T^T (diag(b)-b b^T) T + 0.001 I.
Define g(x)=max_{q^T G q=1} sum_j b_j [(R(x)q)_j]^2.
Assume a simple maximum eigenvalue. Return [g(0), g'(0), g''(0)].
Explain why the direction maximizing sensitivity can change with x
and how that affects the second derivative.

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

Each seed has equal numbers of pairs in the epsilon bands [0.0056,0.008] and [0.016,0.024].
The diagonal metric has entries u and 1/u in either order, with u in [1.28,1.65].
Floor 0.08; 6 modes; 18 hidden pairs per seed.
One rule list must transfer across both regularization bands and both orientations of an area-preserving diagonal metric. Include a paired ablation and compare the sweep tail across the two bands.
The starter extends the two-regime control with an additional high-alignment branch.
The ordered rules in assets/prior_code/policy.json define it exactly.


Measure the expected latency of a synchronous batch of 2 distinct pairs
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

[Pauwels and Vaiter](https://arxiv.org/abs/2207.12717) analyze differentiation of Sinkhorn iterates. Here we solve the augmented fixed point directly, not the derivative of a switching controller.
