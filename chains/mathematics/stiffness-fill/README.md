# Which entries are worth keeping in a sparse approximate inverse?

An engineering stiffness matrix can couple variables with very different physical scales. The largest entries can be misleading. A second problem is redundancy among promising neighbors. A third is allocating a fixed memory allowance when some rows benefit far more than others.

This chain uses real symmetric positive definite blocks extracted from the HB group in the [SuiteSparse Matrix Collection](https://sparse.tamu.edu/about). The solver selects a strictly lower triangular sparsity pattern. The evaluator determines the coefficients itself and computes the resulting log Kaporin measure. A smaller value indicates a more concentrated spectrum by this criterion. It does not certify faster convergence for a given load.

| Task | Allowance | Starter |
| --- | --- | --- |
| [A](tasks/node_a/task.md) | Two original graph edges per row | Largest raw couplings |
| [B](tasks/node_b/task.md) | Two entries within two hops | Largest scaled direct couplings |
| [C](tasks/node_c/task.md) | Up to five entries per row within the same global cap | Conditional selection of up to two |

Each new starter is the preceding comparison method. All tasks allow at most 2n−3 off-diagonal positions in total. Compare the number of entries actually used as well as the cap. A link through any vertex is allowed in B and C, but every chosen column must precede its row. The [public scorer](common/measure.py) checks this directly. Source matrices are disjoint between nodes and splits. Each seed gives a different ordering and extraction. Four blocks from one parent matrix are related, so performance uncertainty is blocked by that parent.

## Reproduction

Use the [pinned image](image/IMAGE_DIGEST.md) with `ENGINE=podman sh replay.sh "$id"`. Run `python3 -B test_factors.py` with NumPy to compare the rowwise score with an independently assembled dense factor and to test invalid supports. Export just one task via `python3 -B bundle.py a /tmp/fill-a` with a fresh destination. Never give the full repository to a solver.

[Local controls](calibration/SUMMARY.md) include a fixed-iteration solver diagnostic and an equal-storage comparison. These blocks have at most 96 rows. They permit exact validity checks. They do not measure scaling to a global finite-element model.

## Background and attribution

- [Kolotilina and Yeremin (1993)](https://doi.org/10.1137/0614004) introduce factorized sparse approximate inverse preconditioning. [Kaporin (1994)](https://doi.org/10.1002/nla.1680010208) develops preconditioning criteria and convergence results.
- [Barrett et al., Templates, Chapter 3](https://www.netlib.org/templates/templates.pdf) discuss preconditioning costs. The three pattern selection rules are independent implementations for this task.
- Data are renamed and symmetrically reordered principal submatrices of publicly archived operators. Each node preserves Matrix Market source headers in source_metadata.txt. See [CC BY 4.0 attribution and modifications](common/LICENSES.md) and [contribution record](contribution_record.md).
