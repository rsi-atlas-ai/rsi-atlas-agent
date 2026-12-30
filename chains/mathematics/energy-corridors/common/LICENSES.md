# Observed demand and modeled storage

Georges Hebrail and Alice Berard, [Individual Household Electric Power Consumption](https://doi.org/10.24432/C58K54), UCI Machine Learning Repository, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The data derivatives remain under these terms. No author endorsement is implied. We use Global_active_power in kW, discard days with missing minutes, take 60-minute arithmetic means, remove dates and construct separate episodes. Each candidate receives the full input profile. The battery, rate limits and wear term are modeling choices. No equipment measurements or financial returns are inferred.

Reference for the modeling approach: N. Moehle, E. Busseti, S. Boyd and M. Wytock, Dynamic Energy Management. Original code terms remain open for discussion.
