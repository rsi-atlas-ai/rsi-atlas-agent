# Pack climate stations before the queries arrive

The same nearest site can be found with very different amounts of work. Grouping by latitude gives little protection against a block spanning an entire ocean. Splitting on several axes helps until an elevation coordinate changes the search metric.

This chain uses station metadata from [NOAA GHCN-Daily](common/LICENSES.md). A plan is a permutation of candidate sites. The actual query locations are absent during planning. The scorer constructs equal-width bounding boxes, visits them by increasing query-specific distance bound and checks every nearest distance against a full scan.

| Node | Starting layout | Additional constraint |
| --- | --- | --- |
| [A](tasks/node_a/task.md) | Coarse latitude strips | Eight-site blocks with an incomplete tail |
| [B](tasks/node_b/task.md) | Exact latitude order | Widths of 8, 12 or 16 and different candidate counts |
| [C](tasks/node_c/task.md) | Recursive horizontal geometry splits | Known weight for elevation in the analog metric |

At A and B the coordinates are three-dimensional Cartesian locations on a sphere. This avoids a discontinuity at the international date line. At C the fourth coordinate is a scaled elevation. That objective is a controlled analog search. It has no empirical claim about climate similarity.

## Check the pruning

For a fixed query with true minimum squared distance d, the scanner must visit precisely the boxes whose lower bound is at most d plus tolerance. A separate public test also checks an antimeridian example and ties. Run `python3 -B test_stations.py` with NumPy. See [the build instructions](image/IMAGE_DIGEST.md) for a disconnected replay via `ENGINE=podman sh replay.sh "$id"`. Use `python3 -B bundle.py a /tmp/station-a` for one fresh workspace. Never supply the entire tree.

[Bentley (1975)](https://doi.org/10.1145/361002.361007) and [Mount's ANN manual](https://www.cs.umd.edu/~mount/ANN/Files/1.1.2/ANNmanual_1.1.pdf) motivate spatial subdivision and geometric search. This specific score counts exact distance calculations. It excludes preprocessing, box evaluation and sorting. See [local checks](calibration/SUMMARY.md) and [contribution record](contribution_record.md).
