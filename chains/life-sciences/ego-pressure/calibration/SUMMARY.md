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

## Direct visual comparison

Each model saw the same nine-frame montages and the same question for each
task. A, B and C show correct answers out of 36. The overall accuracy pools
the three tasks. Some clips overlap across tasks, so the 108 answers cannot
be treated as independent trials.

| Model | Effort | A | B | C | Overall |
| --- | --- | ---: | ---: | ---: | ---: |
| GPT-6.3 Astra | low | 22 | 16 | 21 | 59/108 (54.63%) |
| GPT-6.3 Astra | xhigh | 22 | 14 | 16 | 52/108 (48.15%) |
| GPT-6.2 Astra | xhigh | 20 | 20 | 18 | 58/108 (53.70%) |
| DeepSeek V4.1 Flash 1214 | max | 19 | 20 | 18 | 57/108 (52.78%) |
| GLM-5.4 | max | 19 | 22 | 18 | 59/108 (54.63%) |
| Kimi K3.1 Pro | max | 18 | 20 | 18 | 56/108 (51.85%) |

Both GPT-6.3 Astra runs used ChatGPT. The other four runs used Ark.
On the same 108 questions, Astra answered seven fewer correctly at xhigh
than at low. Five of those seven came from forecasting. Each setting ran
once per example, so sampling variation could also explain the difference.

| Task | Wrong at low, correct at xhigh | Correct at low, wrong at xhigh | Same answer |
| --- | ---: | ---: | ---: |
| A | 1 | 1 | 34 |
| B | 7 | 9 | 20 |
| C | 7 | 12 | 17 |
| Total | 15 | 22 | 71 |

Effort names describe the requested CLI settings. Compute budgets may differ
across providers and models. Each montage contributed one valid answer per
model and effort setting. Three GLM calls timed out without a saved answer and were retried.
The original responses later appeared in the session logs. We used those
original answers and excluded the retries. Using the replacement answers
on B would give 21/36 instead of 22/36.
Session logs were checked for the model, effort and tool calls.

On A, the four Ark models predicted contact on 34 to 36 of 36 images,
although only 18 showed measured contact. Kimi answered “contact” every
time and scored exactly 50%. Accuracy near chance can reflect a strong
response bias. With only three participants, these results offer limited
evidence about difficulty on new participants.

[Aggregate counts](direct.csv) include the number of positive predictions
(contact on A, increasing force on B and C), correct answers per true class
(out of 18) and per participant (p1–p3, out of 12 each).
See the [replication instructions](../../../../experiments/ego_contact_force/chain/README.md#direct-visual-replication)
for model IDs and invocation examples.

## Protocol and scope

- The supervised reference was chosen using only development data. Train and
  validation used three participants and one participant respectively. The
  prior one-person replication was excluded from this comparison.
- The original direct viewer used Codex CLI 0.163.0, GPT-6.3 Astra Low, a fixed node
  prompt and one anonymized montage per call. It received no training data.
  All 108 Astra Low answers parsed. The comparison therefore also reflects access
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
