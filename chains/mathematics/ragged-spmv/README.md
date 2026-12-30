# Packing ragged sparse matrix-vector products

Row length and vector locality pull in different directions. In a sliced layout the longest row determines how much padding a group needs. Grouping by length alone can scatter accesses to the dense vector. This task measures both effects under a declared resource model.

The policy emits two permutations. A separate scorer reconstructs the packed matrix-vector product and checks the answers on three independent input vectors. The permutations cannot replace the operator, modify its entries or drop a tail.

| Node | Constraint | Incoming plan |
| --- | --- | --- |
| [A](tasks/node_a/task.md) | Eight lanes and cheap sector reads | Supplied order |
| [B](tasks/node_b/task.md) | Variable width and costly gathers | Global row-length sort |
| [C](tasks/node_c/task.md) | Reusable vector permutation allowed | Locality-aware row planner |

The rows are extracted from different rectangular [LPnetlib matrices](common/LICENSES.md). A grouping method developed for one matrix must transfer to unseen widths, dimensions and tail lengths. The quantities charged are padded slots and unique dense-vector sectors per slice. Both terms are exactly reproducible without a GPU. The fixed exchange rate is a modeling assumption. Host ordering cost, conversion, occupancy and actual cache behavior can change the ranking on hardware.

## Run

Follow [the environment instructions](image/IMAGE_DIGEST.md) then run `ENGINE=podman sh replay.sh "$id"` from here. Run `python3 -B test_slices.py` with NumPy for a direct nonzero accounting check, a partial-slice fixture and numerical failure checks. Use `python3 -B bundle.py a /tmp/spmv-a` for one fresh node. The solver must see only this export.

[Bell and Garland (2008)](https://mgarland.org/files/papers/nvr-2008-004.pdf) motivate considering memory access in sparse matrix-vector products. [Kreutzer et al.](https://arxiv.org/abs/1307.6209) describe sliced layouts and the interaction of sorting with locality. We use a separate numerical objective and make no claim of measured GPU speedup. See [measurements](calibration/SUMMARY.md) and [contributions](contribution_record.md).
