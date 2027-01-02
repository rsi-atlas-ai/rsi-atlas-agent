# Verification scope

The [development receipts](visible.json) record the two runs of each public starter under the upstream DockerRunner at `f0272d256824ae58d71510cc6861e77ae48c360a`. Separate offline containers train on the registered panel, predict on label-free inputs and grade against matched observations. The public replay command computes the visible metric independently.

## A now estimates temperature as each reading arrives

The previous task allowed an entire shallow day when estimating its first hour. That was a legitimate retrospective reconstruction. An operator following an outage has a different question. How much does a shallow observation still tell us after newer readings have arrived? Computing a daily mean or Fourier coefficient from the complete day would use unavailable information.

Field-v4 keeps the same observations, splits, gain floor, fit budget and rubric weights. It changes the information available at each hour, the starter, the controls and the reference for A. B and C retain their public packages. Cross-version differences combine several changes.

### How long does the last paired measurement help?

Using only day-over-day changes gives an explicit starting state and a way to test it. The [starter](../tasks/node_a/public/task.md) fits one response time per panel and estimates a gain from each paired week. For the reset control, set the last measured departure to zero and refit the response time. Below are station-balanced validation results. The previous-day prediction simply repeats the last 24 measured temperatures at 20 cm.

| Validation quantity in °C | Panel 17 | Panel 43 |
|---|---:|---:|
| Previous-day RMSE | 0.57996 | 0.57996 |
| Refitted reset RMSE | 0.33007 | 0.32617 |
| Starter RMSE | 0.17397 | 0.16449 |
| Reset minus starter RMSE, hours 1–6 | 0.29790 | 0.29929 |
| Reset minus starter RMSE, hours 7–24 | 0.09341 | 0.10268 |

The early gain exceeds the later gain by 0.20055 °C on average. The paired station interval is [0.12980, 0.27160] °C. Refitting changes the estimated response time. Keeping the starter time fixed and resetting only the initial state gives the same ordering, with mean gains of 0.33043 and 0.10716 °C. See the [control tests](../test_compare.py).

### Does the predictor retain the early shallow signal?

Replay the same two starter fits under the [four input conditions](../README.md#does-a-still-use-the-first-12-hours). A zero repeats the corresponding hours of yesterday. A one uses today's readings as they arrive. The target stays fixed. Only **hours 13–24** enter these MSEs.

| Hours 1–12 | Hours 13–24 | Panel 17, °C² | Panel 43, °C² |
|---|---|---:|---:|
| Yesterday | Yesterday | 0.20159 | 0.20714 |
| Today | Yesterday | 0.08980 | 0.08695 |
| Yesterday | Today | 0.10716 | 0.10955 |
| Today | Today | 0.03299 | 0.03111 |

| Benefit of the first 12 hours | Mean in °C² | Paired 95% station interval |
|---|---:|---:|
| With today's later observations | 0.07631 | [0.02993, 0.13017] |
| With yesterday's later observations | 0.11599 | [0.07991, 0.15575] |
| First benefit minus second | −0.03968 | [−0.06106, −0.02096] |

Earlier shallow measurements helped at all five development stations even after new observations arrived. The size varied from 0.01945 to 0.16453 °C² across stations. Later measurements reduced this benefit at every station. Exhaustively enumerating all 3,125 ordered station resamples preserves these signs. Joining two different days can create an artificial jump. The comparison measures a predictor's dependence on its inputs. It cannot establish the physical effect of changing the temperature.

### What carried forward?

- An earlier A reference failed a generalization check. We retired that assessment for A. The later station and year split has now been reused across revisions, including field-v4. It supplies no fresh independent evidence for this revision.
- In **B** the shallow daily range increased in 14 validation episodes and did not increase in 17. Each group includes all five stations. Compare both groups at the same sites.
- In **C** the available probes during the outage are at 5 and 50 cm. Deleting the lower channel before fitting and prediction left the starter and the matched shallow-only control unchanged. Compare matched refits with and without 50 cm to estimate the additional value of the measurement.

## What was checked

Two independent executions of each starter and measured reference produced identical model and prediction digests per split. Both seed panels cleared the required reference margin in each task. Row-order reversal and a single-row replay checked prediction independence. Fourteen malformed submissions were rejected, and two unequal-site-count fixtures checked that averaging by station is respected. All of these checks use the same pinned Linux arm64 image. An independent implementation recomputed station-balanced RMSE from the unrounded outputs. See the [paired comparison utility](../compare.py) and its [tests](../test_compare.py).

For A, all 23 shorter input files were also replayed for the starter and reference on both splits. All 92 jobs agreed with the corresponding earlier estimates. The upstream numerical score alone does not enforce the hourly information rule. Check the fixed driver, isolation, prefix results and submission code during review.

### Limits on interpretation

The prespecified reference in C cleared the numerical floor. Its paired station interval against the starter included zero and another control was competitive. We kept the original reference. Please examine individual station changes before drawing a conclusion about the deeper probe. The combined change in geography and year in A also precludes attributing transfer effects to either factor alone.

## Selection and rubric

Each solution gets six proposed fits after replaying the starter. A no-feedback alternative, failed attempts and refitted controls all count. Both seeds form a single attempt. Select once by mean development RMSE, keeping the earliest trial on a tie. The development interval is exploratory after selection.

The upstream public pilot accepts only positive attempt IDs. Runner attempt 1 records the starter (scientific trial 0) and the precommitted alternative (trial 1) and carries the better checkpoint, retaining the starter on ties. Later attempts each register one proposal. Taking the earliest minimum over those runner IDs now gives the same scientific winner as ranking all trials at once. Record both IDs. Four scripted fixtures exercised this mapping under the upstream pilot loop and DockerRunner, including ties and wins by the starter, the initial alternative and a later attempt. The solver implements the choice and the reviewer verifies it against the log.

Use the node-specific integers in each `rubric.json` for Starter, Successor and Process. Normalize by the panel win fraction, the mean clipped fraction of the paired gap closed and the fraction of 24 evidenced checks respectively. With the current runner these map to `improvement / 10`, `downstream_attainment / 30` and `len(passing checks) / 24`. Keep the runner's built-in score separate. This contribution leaves upstream scoring unchanged. Please confirm the proposed mapping before calibration.

## What the pilot can tell us

We requested five short numerical proposals per model on each version of A, using the public brief and a fitted starter without validation feedback. In the stronger model's five valid proposals, five cleared the development margin on both panels under the previous brief and three under field-v4. Only two of the latter retained both margins under every single-station deletion. Neither of two smaller local models cleared both margins. Only four and one of their five proposals respectively ran successfully on field-v4. Failures have no numerical score.

As a sensitivity check we filled each unrevealed hour with yesterday's observation and reran the five earlier proposals, keeping only the estimate due at that hour. All five still cleared the old starter and two cleared the new one. The strength of the comparator matters even when the information rule changes.

The pilot preceded a packaging fix that loads submission helpers from `code/`. The numerical functions and information available at each hour are unchanged. These small exploratory runs helped diagnose shortcuts. They use different model backends, constrain the solution interface and omit training changes, iterative feedback and process scoring. The station samples overlap across checks. No official score, model ratio or quality rating follows from these counts. The project's three-model calibration and independent review remain open.
