# Sources, transformations and attribution

Data source: NASA/JPL Solar System Dynamics, [Horizons](https://ssd.jpl.nasa.gov/horizons/), geometric vectors for Moon (301) and, when disclosed, Sun (10) relative to Earth's center (399), DE441, retrieved 2026-12-30. [API documentation](https://ssd-api.jpl.nasa.gov/doc/horizons.html). Background: Park, Folkner, Williams and Boggs (2021), [The JPL Planetary and Lunar Ephemerides DE440 and DE441](https://doi.org/10.3847/1538-3881/abd414). Gravitational parameters are from [JPL's astrodynamic parameters](https://ssd.jpl.nasa.gov/astro_par.html).

The included records are transformed numerical facts used for scientific comparison. Public material uses a small selection of dates during 1994–1999 TDB. The initial geometric vectors and sampled targets are expressed in an independently rotated frame for each arc. We omit calendar dates, archive headers and all kernels. No NASA or JPL endorsement is implied. No rights are asserted over the source ephemeris or third-party publications.

Illustrative equations are implemented independently. The draft adds no license to the original code. Project distribution terms should be confirmed before merge.
