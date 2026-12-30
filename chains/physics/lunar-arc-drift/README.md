# How long does a measured orbital correction stay useful?

A one-day velocity residual can be an excellent clue to the missing acceleration and a poor forecast of its future direction. Here an agent predicts the geocentric state of the Moon. The question is whether more information about the external field, or simply a better time step, explains an improvement.

Each case starts from two relative state vectors one day apart. JPL Horizons DE441 supplies the independent target states. DE441 is a fitted ephemeris. These are neither raw telescope measurements nor rollouts of one of the tested integrators. A coordinate rotation removes the privileged ecliptic axes. Elapsed time, positions and velocities remain physically consistent.

| Node | Last requested day | Starter | Evidence added |
| --- | ---: | --- | --- |
| [A](tasks/node_a/task.md) | 3 | Carry yesterday's acceleration defect forward | Only two Moon states |
| [B](tasks/node_b/task.md) | 14 | Infer a fixed tidal axis from that defect | Sun position and the ecliptic pole |
| [C](tasks/node_c/task.md) | 84 | Rotate the solar vector at uniform mean motion | Geocentric velocity of the Sun |

The A comparator becomes B's starter. B's comparator becomes C's starter. A solution cannot access the next node while solving its own. The loss is the mean across arcs of RMS state error in km-equivalent, weighting a velocity error by one day. It is measured separately for two sets of years. Between-node scores are not a difficulty ranking because the horizon also changes.

## Reproduce

From this directory follow [the image recipe](image/IMAGE_DIGEST.md) and run `ENGINE=podman sh replay.sh "$id"` with the built image ID. It creates a separate read-only workspace per node and reproduces the [public measurements](calibration/SUMMARY.md). To inspect one export use `python3 -B bundle.py a /tmp/lunar-node-a` with a fresh destination. A solver receives only that export. Never mount this entire chain. Run `python3 -B test_geometry.py` with NumPy installed to check rotation and metric conventions on public data.

## Method and sources

- [Park et al. (2021), AJ 161, 105](https://doi.org/10.3847/1538-3881/abd414) describe the source ephemerides, their observational fits, and the difference between DE440 and DE441. Neither model's published precision is an evaluation threshold.
- [Fitzpatrick, Earth–Moon–Sun system](https://farside.ph.utexas.edu/teaching/celestial/Celestialhtml/node100.html) motivates the differential acceleration in Earth-relative coordinates. Our empirical defect and inferred-axis starters are task-specific numerical approximations.
- [Solar orbit, equations 11.41–43](https://farside.ph.utexas.edu/teaching/celestial/Celestialhtml/node101.html) motivate examining what an approximation to solar motion discards. See also [the lunar equations](https://farside.ph.utexas.edu/teaching/celestial/Celestialhtml/node102.html). The sequence is a controlled progression, not a claim about historical precedence.

[Data attribution](common/LICENSES.md) · [Contribution record](contribution_record.md). For domain review. No official model calibration result is claimed.
