# Local pilot v2 · December 31, 2026

Three new participants each supplied 12 examples per task, balanced by hand
and class. The reference and direct viewer received identical JPEGs within
a task. Each clip contains nine frames, and no visible frame is shared by
two clips in the same task. Different tasks can overlap. The dataset is public.
Reserve new participants before independent calibration.

| Task | Zero starter | Astra Low | Reference 11 | Reference 29 | Control 11 | Control 29 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A · contact | 18 | 22 | 25 | 24 | 18 | 18 |
| B · recent loading | 18 | 16 | 23 | 23 | 22 | 21 |
| C · future loading | 18 | 21 | 24 | 23 | 18 | 17 |

All entries are correct answers out of 36. The two reference columns are
training seeds on the same images. Each control changes the visual input
at prediction time only, as specified in chain.yaml. Masking input tiles
can itself shift the image distribution. On B, reversing history costs just
one or two correct answers, so temporal order alone is a weak explanation
for the reference's advantage.

| Task | Participant 1 | Participant 2 | Participant 3 |
| --- | --- | --- | --- |
| A | 9 / 11 / 11 | 6 / 7 / 6 | 7 / 7 / 7 |
| B | 5 / 8 / 9 | 7 / 8 / 8 | 4 / 7 / 6 |
| C | 8 / 7 / 6 | 6 / 9 / 8 | 7 / 8 / 9 |

Each cell lists Astra, seed 11 and seed 29 correct counts out of 12.
The forecast reference trails Astra on the first participant. The sample
is too small to estimate a population effect reliably.

## Protocol and scope

- The supervised reference was chosen using only development data. Train and
  validation used three participants and one participant respectively. The
  prior one-person replication was excluded from this comparison.
- The direct viewer used Codex CLI 0.163.0, GPT-6.3 Astra Low, a fixed node
  prompt and one anonymized montage per call. It received no training data.
  All 108 direct answers parsed. The comparison therefore also reflects access
  to supervision. It does not measure autonomous research performance.
- The starter and reference each trained once per task with seeds 11 and 29.
  The repository DockerRunner executed two prediction and scoring passes per
  trained artifact. Prediction files matched byte for byte and metrics were
  identical. The controls each ran once. See [sanitized job records](replay.json).
- All three local Stage 9 packages passed validate_task with the default
  threshold of 0.5 percentage points above the starter for both seeds.
  This is structural validation only. The zero starter is deliberately
  simple and is tied with the expected accuracy of random guessing.
- The shared local Linux arm64 image ID was
  `sha256:ccacb7a91c0d484029cfb5fb17948177f1b26dfbdd35a11f692c4d45a42cc02f`.
  Jobs used two CPUs, 2048 MiB, no GPU and no network. A separate public
  validation replay scored 6/12 on each node for each seed.
- [Official calibration](https://rsi-atlas.ai/contribute/) requires separate
  research sessions, reviewer checks and private evaluator handoff. The
  direct binary accuracies above are not the 100-point calibration scores.
