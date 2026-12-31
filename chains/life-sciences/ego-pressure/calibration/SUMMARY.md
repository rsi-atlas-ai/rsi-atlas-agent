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

All entries are correct answers out of 36. The two reference columns use the
fingertip ExtraTrees classifier trained on three participants with different
random seeds. Each control changes the visual input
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

## Held-out leaderboard

**Fingertip features + ExtraTrees** uses scikit-learn 1.10.0's
`sklearn.ensemble.ExtraTreesClassifier` (256 extremely randomized decision
trees) trained from scratch. There is no pretrained backbone. A fixed
image-processing pipeline converts nine RGB frames to 376 values. Of
these, 240 summarize fingertip appearance and contour changes, and 136
describe motion using Lucas–Kanade optical flow and fingertip displacement.
These visual cues approximate deformation. The only fitted component is
the classifier, which averages the trees' class probabilities.

We fit a separate binary classifier for each task and seed (11 and 29),
using 36 or 72 labeled clips per task. A predicts contact, B predicts a
recent force increase and C predicts a future increase. Sensor readings
supply the training labels only. The **EgoTac H4 + ExtraTrees** rows use
the same classifier settings with 45 features from frozen EgoTac weights.
The **constant zero** starter always returns 0.

All methods used the same test montages. Direct viewers received identical
task prompts. The supervised rows report individual training seeds.
Download the [complete leaderboard](leaderboard.csv). A, B and C show correct answers out of 36. The overall accuracy pools
the three tasks. Some clips overlap across tasks, so the 108 answers cannot
be treated as independent trials.

| Model | Effort or run | A | B | C | Overall |
| --- | --- | ---: | ---: | ---: | ---: |
| Fingertip features + ExtraTrees | 6 train / seed 11 | 29 | 31 | 26 | 86/108 (79.63%) |
| Fingertip features + ExtraTrees | 6 train / seed 29 | 28 | 31 | 25 | 84/108 (77.78%) |
| EgoTac H4 + ExtraTrees | 6 train / seed 11 | 21 | 22 | 20 | 63/108 (58.33%) |
| EgoTac H4 + ExtraTrees | 6 train / seed 29 | 24 | 22 | 18 | 64/108 (59.26%) |
| Fingertip features + ExtraTrees | 3 train / seed 11 | 25 | 23 | 24 | 72/108 (66.67%) |
| Fingertip features + ExtraTrees | 3 train / seed 29 | 24 | 23 | 23 | 70/108 (64.81%) |
| EgoTac H4 + ExtraTrees | 3 train / seed 11 | 22 | 22 | 16 | 60/108 (55.56%) |
| EgoTac H4 + ExtraTrees | 3 train / seed 29 | 22 | 21 | 15 | 58/108 (53.70%) |
| Constant zero | starter | 18 | 18 | 18 | 54/108 (50.00%) |
| GPT-6.3 Astra | low | 22 | 16 | 21 | 59/108 (54.63%) |
| GPT-6.3 Astra | xhigh | 22 | 14 | 16 | 52/108 (48.15%) |
| GPT-6.2 Astra | xhigh | 20 | 20 | 18 | 58/108 (53.70%) |
| DeepSeek V4.1 Flash 1214 | max | 19 | 20 | 18 | 57/108 (52.78%) |
| GLM-5.4 | max | 19 | 22 | 18 | 59/108 (54.63%) |
| Kimi K3.1 Pro | max | 18 | 20 | 18 | 56/108 (51.85%) |

### Training set expansion

We added three participants to the original three for training only.
Each task now has 72 labeled examples, with three examples per hand and
class per participant. Validation (one participant, 12 examples per task)
and evaluation (three other participants, 36 examples per task) stayed
fixed. Neither split contributed training samples. We discarded partial
direct-viewer runs on the added participants from the comparison and
retained the original six direct-viewer results.

| Features | Training participants | A | B | C | Overall | Change |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Fingertip | 3 | 68.06% | 63.89% | 65.28% | 65.74% | — |
| Fingertip | 6 | 79.17% | 86.11% | 70.83% | 78.70% | +12.96 pp |
| EgoTac H4 | 3 | 61.11% | 59.72% | 43.06% | 54.63% | — |
| EgoTac H4 | 6 | 62.50% | 61.11% | 52.78% | 58.80% | +4.17 pp |

These are means across seeds 11 and 29. Both classifiers retain 256 trees.
EgoTac weights stayed frozen. For the added training clips we reused
features from the resized RGB frames before montage JPEG encoding. The
original training and evaluation features came from decoded JPEGs.
The comparison therefore also varies preprocessing and participant mix.

The largest change was in recent loading. The fingertip model scored
31/36 on B for each seed, but only 7/12 and 6/12 on validation. The test
set had already been scored in the pilot. This local follow-up cannot
establish generalization to fresh participants. It leaves the original
three-person training protocol, Docker replay and Stage 9 evidence intact.
See [six-person training results](training6.csv) for validation and test
counts by seed and participant. Each p1–p3 column is out of 12.

### Original supervised transfer experiment

The fingertip reference averaged 65.74% over seeds 11 and 29. EgoTac H4
with a trained classifier averaged 54.63%. Forecasting contributed the
largest difference (23.5 vs 15.5 correct out of 36 on average). Both
methods used 36 labeled training montages per task. Direct viewers saw
no labeled examples. Seeds reuse the same test images.

We selected the fingertip reference on validation data before held-out
evaluation and kept the feature design and classifier settings fixed.

The alternative uses frozen [EgoTac H4 code](https://github.com/Mr-Zwkid/EgoTac/tree/87ba7059304bd581050315f3a9af3029710ed690)
and [weights](https://huggingface.co/wkzhang/EgoTac/tree/fd2a5b12ed64aef699046d56e235c8201914ea58).
Four-frame RGB windows end at frames 4, 6, 8 and 9. We pooled hand-vertex
force and contact outputs into 45 features for the classifier. This tests
transfer to binary pad measurements. It does not estimate calibrated pad
force in newtons. The follow-up used PyTorch 2.16.0 on MPS and scikit-learn
1.10.0 locally, outside the reference Docker replay.

| EgoTac seed | Task | Validation /12 | Test /36 | Correct negatives /18 | Correct positives /18 | Participants /12 each |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| 11 | A | 7 | 22 | 4 | 18 | 9 / 6 / 7 |
| 29 | A | 7 | 22 | 4 | 18 | 9 / 6 / 7 |
| 11 | B | 3 | 22 | 17 | 5 | 6 / 7 / 9 |
| 29 | B | 3 | 21 | 16 | 5 | 5 / 7 / 9 |
| 11 | C | 7 | 16 | 12 | 4 | 5 / 5 / 6 |
| 29 | C | 7 | 15 | 12 | 3 | 5 / 5 / 5 |

### Direct visual comparison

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
across providers and models. Each direct viewer contributed one valid answer per montage for each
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

[Direct viewer counts](direct.csv) include the number of positive predictions
(contact on A, increasing force on B and C), correct answers per true class
(out of 18) and per participant (p1–p3, out of 12 each).
See the [replication instructions](../../../../experiments/ego_contact_force/chain/README.md#direct-visual-replication)
for model IDs and invocation examples.

## Protocol and scope

- The original supervised reference was chosen using only development data. Train and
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
