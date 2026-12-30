# How far can one tide gauge carry a reconstruction?

A missing record can hide both tidal structure and a water-level change that persists across a bay. When does adding more astronomical frequencies help? When does the coincident record of another station matter more?

This retrospective problem uses **observed** hourly heights at Alameda, California. We mask an interval in each 38-day window. An estimator receives both sides of the gap. A station's mean sea level is a local reference, so a nearby gauge cannot simply substitute for Alameda.

| Node | Missing span | Starting estimate | New question |
| --- | ---: | --- | --- |
| [A](tasks/node_a/task.md) | 12 h | M2 and K1 plus an intercept | How much of the mismatch at the edges will persist? |
| [B](tasks/node_b/task.md) | 72 h | Four constituents and a smoothed residual bridge | Does a more expressive harmonic fit account for the longer outage? |
| [C](tasks/node_c/task.md) | 168 h | Ten constituents and local residual means | Does a synchronous gauge contain useful information beyond a local fit? |

Each comparator becomes the next starter. Methods receive a single exported node. Evaluate one RMSE in millimetres for each gap and then average over gaps within each registered seed. This gives each outage one vote. Horizon and evidence change together, so compare paired methods within a node.

## Data

NOAA CO-OPS stations [9414750](https://tidesandcurrents.noaa.gov/stationhome.html?id=9414750) and [9414290](https://tidesandcurrents.noaa.gov/stationhome.html?id=9414290), hourly heights, GMT, metres relative to each station's MSL. Months are not concatenated across record boundaries. Windows are disjoint across the nodes, the calibration years and the public splits. Each scored observation had zero in the two returned quality-flag columns. The supplied context may include flagged observations. The outage is simulated and the missing heights are actual observations. See [attribution](common/LICENSES.md).

The public splits contain numeric NPZ sidecars. records.py resolves array keys without enabling pickle. The compact vector levels has the gap removed. The San Francisco series is available only in the final node. This research exercise is not suitable for navigation.

## Reproduction and interpretation

Use [the environment instructions](image/IMAGE_DIGEST.md) to prepare the locked image. From this directory run `ENGINE=podman sh replay.sh "$id"` and compare against [the public log](calibration/starter-replay.txt). Run `python3 -B test_outages.py` with NumPy for gap indexing, additive offsets and gauge visibility checks. To inspect one workspace, run `python3 -B bundle.py a /tmp/tide-a` with a fresh destination. Never give the full repository to a solver.

[Parker (2007), Chapter 3](https://tidesandcurrents.noaa.gov/publications/Tidal_Analysis_and_Predictions.pdf) explains harmonic fitting with gaps. [Codiga (2011)](https://www.po.gso.uri.edu/~codiga/utide/2011Codiga-UTide-Report.pdf) discusses least-squares estimation and constituent selection. Our short-window approximations are independently implemented for this protocol. The comparisons and their limitations are documented in [local checks](calibration/SUMMARY.md). See the [contribution record](contribution_record.md).
