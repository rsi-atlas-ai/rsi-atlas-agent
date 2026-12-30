# Lunar arc checks

## Public replay

Two identical predictions for each validation split, with targets stripped from the prediction input. Each seed has three arcs. Loss is mean arc error in km-equivalent, lower is better.

| Starter | Seed 17 | Seed 41 |
| --- | ---: | ---: |
| Constant defect | 237.010 | 178.046 |
| Fixed tidal axis | 1,525.339 | 4,943.990 |
| Uniform solar motion | 562.507 | 793.824 |

The [raw public log](starter-replay.txt) was captured with one CPU, 1 GiB, no network and an immutable Linux amd64 image. A second clean offline build with the same Podman settings produced the same image ID.

## Local numerical controls

- Fixed the comparators before evaluating 24 additional arcs per node, with no overlapping days across nodes or splits. Repeated training, prediction and independent evaluation in fresh containers. Each stage matched byte for byte. All three local Stage 9 packages passed the unmodified upstream structural validator with the default settings.
- Both sets of years showed a lower mean error at every node. The same direction held in each of the 72 individual comparisons. This is a numerical feasibility result. The gap size, particularly at C, may make the task too easy for some agents.
- Repeating the six forecasts with a second proper rotation changed the states, after transforming back, by less than 0.0001 km-equivalent per arc. Halving the time step preserved the ranking. The most accurate long-arc method became slightly worse on average at the finer grid. Smaller truncation error alone does not ensure better agreement with a fitted ephemeris.
- Removing the measured initial solar velocity at C while retaining the same time integration scheme increased error on every confirmation arc. This diagnostic uses a circular velocity substitute. It does not isolate the effect of every omitted force.
- The evaluator rejected 16 malformed submissions per node, including mixed identity types, missing cases, duplicate keys, strings, booleans, NaN and self-reported scores. All hidden inputs, reference implementations and answers stay outside this tree.

The proposed weights are 22/43/35, 20/45/35 and 20/50/30 in starter/successor/process order. There are zero formal calibration sessions. Domain review, the quality grade and the three-model separation test remain open.
