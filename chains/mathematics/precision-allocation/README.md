# Where should a reduction kernel spend its precision?

A normalized weighted sum involves rounding the operands, forming the products and reducing the numerator and denominator. Improving one of these stages need not repair another. Here an agent allocates a fixed budget across 24 rows before it sees the underlying operands.

The values are measured critical temperatures from [UCI](common/LICENSES.md). Logits come from distances between the accompanying material feature vectors. The target is agreement with the same weighted average computed in binary64. This is a numerical arithmetic experiment. Its error has units of temperature but says nothing about predicting superconductivity in new materials.

| Node | Allowance | Policy at the start |
| --- | --- | --- |
| [A](tasks/node_a/task.md) | Twelve binary16 tree slots | Prioritize the longest reductions |
| [B](tasks/node_b/task.md) | Trees for every row and eight promotions | Prioritize sensitivity to summation order |
| [C](tasks/node_c/task.md) | Variable fees and optional full binary32 operands | Promote large local values first |

A mode is an integer. The scorer performs the actual operations, including odd-length tail handling. A policy cannot substitute a more accurate output, exceed the precision budget or see case identifiers as features. The pilot diagnostics are assumed available on both sides. Any deployment evaluation would have to pay for them.

## Evidence and reproduction

[Blanchard, Higham and Higham](https://arxiv.org/abs/1909.03469) analyze shifted softmax evaluation. [Micikevicius et al.](https://arxiv.org/abs/1710.03740) discuss mixed precision. [KernelBench](https://arxiv.org/abs/2502.10517) motivates separating numerical checks from device performance. We use explicit rounding semantics with independently written code. We have no timing claim about a GPU.

Follow [the build instructions](image/IMAGE_DIGEST.md) and use `ENGINE=podman sh replay.sh "$id"` from here. Run `python3 -B test_rounding.py` with NumPy to test tails, budget enforcement and numerical invariants. Export one workspace at a time with `python3 -B bundle.py a /tmp/reduction-a` and a fresh destination. [Numerical controls](calibration/SUMMARY.md) · [Contributions](contribution_record.md).
