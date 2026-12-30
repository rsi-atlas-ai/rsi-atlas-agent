# What the matched controls show

Two runs of the public validation prediction matched byte for byte. Each seed has four patches. Lower is better, in 8-bit intensity units.

| Starter | Seed 17 | Seed 41 |
| --- | ---: | ---: |
| Fixed inverse | 14.589 | 14.426 |
| Row interpolation and Fourier filtering | 9.562 | 11.678 |
| Masked stationary reconstruction | 10.892 | 10.961 |

[Public replay log](starter-replay.txt). Both methods were run twice for each of the three tasks in fresh, disconnected CPU containers. The three local Stage 9 packages passed structural validation without demo mode. Each evaluator rejected 16 malformed predictions. No official review score or agent separation result exists yet.

## Additional experiments on disjoint source images

Five additional scenes contributed four patches per node. The same 60 cases were used for the following exploratory controls. Resample whole scenes for uncertainty. Treat the results cautiously given the small number of parent images.

- **Noise dependence.** A showed a substantial improvement over the starter but fixing the comparator's noise setting at 0.0175 increased its mean loss by only 0.055 intensity units. Only 11 of 20 cases favored adapting the noise setting. The gain cannot be attributed to that choice alone.
- **Missing measurements.** At B, treating interpolated samples as valid observations increased the mean error by about 2.10. All 20 cases favored respecting the mask. The mean patch RMSE restricted to missing detector locations fell from 17.70 to 12.00.
- **Spatial variation.** At C, suppressing the focus gradient increased the mean error by 1.79, but two cases favored the simpler model. A numerical adjoint test on the 20 masks had maximum absolute inner-product discrepancy below 2e-14. Naively applying the forward blur as its own transpose gave a mean discrepancy above 1 on the same probes.

These are results of numerical estimators under the given forward operator. The proposed per-node starter/successor/process allocations are 25/40/35, 22/43/35 and 20/45/35. Both the rubric and model difficulty require domain review.
