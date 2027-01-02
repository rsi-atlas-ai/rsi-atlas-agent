# Contribution record

Proposing contributor — Meng Yu, Independent (GitHub @Frank2V).

The contributor directed the search for a verifiable science benchmark and set the verification and non-duplication requirements. Codex assisted extensively with topic selection, literature checks, experimental design, implementation, execution, analysis, packaging and drafting. The technical work includes the masking protocol, station split, three starter implementations, independent private assessment and matched controls. Human technical review, CRediT roles and manuscript approval remain to be confirmed. This record makes no authorship claim.

The original NOAA measurements are credited to Palecki et al. (2013), [U.S. Climate Reference Network Products](https://doi.org/10.7289/V5H13007), NOAA NCEI, Hourly02 soil temperature data with a 2023 public subset, accessed 2027-01-01 and 2027-01-02. See [Bell et al. (2013)](https://doi.org/10.1175/JHM-D-12-0146.1) and [NCEI access and use conditions](https://www.ncei.noaa.gov/access/metadata/landing-page/bin/iso?id=gov.noaa.ncdc%3AC00546). These are transformed, publicly distributed federal station observations. No ownership of the measurements or endorsement by NOAA is claimed. Users should assess suitability for their application.

The implementations were written for this chain using the mathematical sources in each task. No third-party article text, paper figures, external implementation, model weights, API keys or personal records are included. The versioned dependency and Docker manifests identify third-party runtime components. All non-public assessment materials require a separate reviewer handoff.

The contributor requested stronger tests of task difficulty. Codex implemented and tested the revised starters, sensor restriction, fresh station split and reviewer tools. Exploratory model runs informed development. They do not establish formal calibration or acceptance.

For field-v3.1 the contributor requested repeated testing and revision. Codex refined the validation comparisons, tested trial selection against the upstream runner, separated the replay inputs by stage, and checked new receipts against the prior numerical outputs. The public package contains no generated solver submissions or conversations.

For field-v3.2 the contributor requested further difficulty checks. Codex ran numerical pilots, designed the four-condition validation exercise in A, and checked the paired estimates with an independent calculation. The public task text informed the pilots. No private assessment material went to a solver.

For field-v4 the contributor requested a harder scientific question at unchanged scoring thresholds and a comparison across models. Codex designed and tested the hourly protocol, response model, predictor checks and paired diagnostics. The public development results informed the design. The evaluation population is reused. The contributor and reviewers still need to assess the scientific interpretation.
