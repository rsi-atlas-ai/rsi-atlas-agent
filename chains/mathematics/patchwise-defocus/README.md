# When an inverse filter sees the wrong camera

How much of a reconstruction gain comes from stronger regularization, and how much simply comes from using the right measurement operator? This chain separates a blurred but complete image, the same class of sensor with missing data, and a field whose focus varies across the frame.

Each case uses a 64 by 64 grayscale crop of an existing image. A prescribed optical simulation produces the input. The original, unblurred crop supplies the target. The experiment is about inverse problems with controlled degradations. It does not establish performance on paired real camera captures.

| Task | Observation | Starter | Matched control |
| --- | --- | --- | --- |
| [A](tasks/node_a/task.md) | Uniform blur, known read-noise level | Stabilized scalar inverse | Hold the noise setting fixed |
| [B](tasks/node_b/task.md) | Dead channels and detector islands | Interpolate, then regularize in the frequency domain | Give interpolated values measurement weight |
| [C](tasks/node_c/task.md) | A known focus gradient with two widths | Mask-aware single-width reconstruction | Replace the varying response with its spatially uniform counterpart |

Each comparator becomes the next starter. A node is a separate workspace. The metric is mean patch RMSE on the 0 to 255 intensity scale, averaged within each seed. The full image counts, including positions without measurements. Error on missing pixels and at edges provides two distinct diagnostic views.

## Reproduce

Follow the [locked image recipe](image/IMAGE_DIGEST.md) and run `ENGINE=podman sh replay.sh "$id"` from here. Compare to the [public log](calibration/starter-replay.txt). Run `python3 -B test_optics.py` with NumPy and SciPy to check constant fields, array order, masks and shift-invariant convolution. Use `python3 -B bundle.py b /tmp/optics-b` for one read-only export into a fresh directory. Do not mount the entire tree into a solver.

## Evidence and limits

[Hansen, Nagy and O'Leary, Chapter 1](https://www.imm.dtu.dk/~pcha/HNO/chap1.pdf) illustrate the difference between uniform and spatially varying blur. [Getreuer (2012)](https://doi.org/10.5201/ipol.2012.g-tvd) discusses deconvolution with separate data and regularization terms. The methods here independently implement quadratic regularization and controlled ablations. They do not replicate a published performance table.

[The four public images](common/LICENSES.md) and confirmation images come from different sources within the scikit-image sample collection. The splits share no parent image. We sample nonoverlapping grid crops with a standard deviation of at least 0.025 on the unit scale. This screen excludes nearly uniform fields. Each node uses different crops, so use within-node paired comparisons. [Numerical checks](calibration/SUMMARY.md) · [Contribution record](contribution_record.md)
