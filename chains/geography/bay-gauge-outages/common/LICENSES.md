# Sources and scope of use

Credit: NOAA National Ocean Service, Center for Operational Oceanographic Products and Services. The original source is the [CO-OPS Data API](https://api.tidesandcurrents.noaa.gov/api/prod/) and its verified hourly heights product. Public numerical excerpts were downloaded on 2026-12-30. Requests use hourly_height, datum MSL, units metric, time_zone gmt, format csv. The data are US federal station observations. No license is asserted over NOAA data. There are no logos, station photographs, charts or third-party map products in this contribution.

We extract 38-day windows, remove timestamps, filter the target gap by both published quality flags and omit a contiguous set of values. The exported numbers are in metres. Only labeled public windows include their targets. The transformations are ours. This experimental research package is not an official product and implies no NOAA endorsement. Do not use for navigation.

Public data are drawn from 2010–2011 and 2013–2014. See [station metadata](https://tidesandcurrents.noaa.gov/stationhome.html?id=9414750) for the target gauge. The draft specifies no additional terms for original code pending agreement with maintainers.
