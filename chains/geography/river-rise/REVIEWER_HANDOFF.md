# Reviewer handoff

This PR submits the public River Rise chain for technical and scientific review. Contributor identity, human contributions, AI assistance, funding and conflicts are recorded in [contribution_record.md](contribution_record.md).

## Private evaluator identity

- Archive: `river-rise-seasonal-evaluator-private.zip`
- Size: 35,420,660 bytes
- SHA-256: `94121282d575d7efcc7ce1f41e0317d15a708b6a281bc009a7c98cd989791fc8`
- Contents: held-out queries and labels, evaluator and reference programs, acquisition audit, reproduction records, negative controls and CLI adapters for the three nodes.

The archive is prepared but has not yet been delivered to a designated reviewer. Please identify the approved private handoff channel in this PR. It must not be committed to this public repository or supplied to a solver.

## Reproduction and remaining review

1. Verify the public `SHA256SUMS` and follow [image/README.md](image/README.md) to build the pinned CPU environment.
2. Run the three isolated starter smoke commands in [README.md](README.md); keep each participant limited to one allowlisted workspace.
3. After receiving the private archive, validate each stage with the official CLI:

```sh
rsi-atlas validate-task --path evaluator/river-rise/nodes/node_a
rsi-atlas validate-task --path evaluator/river-rise/nodes/node_b
rsi-atlas validate-task --path evaluator/river-rise/nodes/node_c
```

The archived CLI checks found all three stages structurally valid and reference-gap qualified. They did not grant scientific acceptance. Review the scientific scope, the local 35/30/35 rubric and its relationship to the repository's formal evaluation, then arrange independent calibration and the official `accept`/freeze process. Local reference comparisons are not formal model scores. Aggregate resource limits also require confirmation on the review host.

The task data, reference programs, numerical thresholds and historical results have not changed in this contributor-record update.
