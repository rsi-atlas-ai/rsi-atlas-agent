# V8 Linux verification

The [public starter logs](../README.md#replay-a-starter-on-linux-x86-64)
contain the training receipt and stdout for each node, plus per-case public
measurements from R0. Both R0 ledgers agree with each other and reproduce
the work values printed by the container. There are 18 public training and
18 validation pairs per node.

Each private package passed structural validation. On every node the
starter and reference each completed one training job, two predictions
and two evaluations in the same offline CPU image. The replays agreed.
The reference improved over the starter on all three seeds per node
and passed all nine independent response probes per node. The unchanged
starter has no probe answers. The private materials are available to
assigned reviewers separately.

## V8.1 calibration request

The starter logs above still apply. A retains its original reference.
The revised B and C references each passed two matching local prediction
and evaluation replays and all nine probes. The original Linux reference
receipts above apply to V8, not the replacement controllers.

Please coordinate shared Linux compute and API credits for three nodes,
three models and five independent sessions per model per node. Confirm
the rubric and replay the private package on Linux before starting.
See the [retrospective pilot comparison](../PILOTS.md).
