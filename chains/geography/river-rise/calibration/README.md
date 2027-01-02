# Local preflight

[Startup and prediction log](starter-development.csv) records the three starters on visible 2024 observations. Durations include container startup. The two seed rows share each measured job. Avoid adding those durations twice. The tests ran on Linux x86-64 with a single CPU affinity, NumPy 2.3.5, Python 3.12.16 and Podman 5.8.1. No accelerator was used.

Each prediction was repeated from the same training artifacts. A separate procedure relabelled, reversed and subsetted the query records. Reviewers retain the exact outputs, independent scorer, paired intervals, stress checks and references. 3 of three comparisons met their local numerical gates. Independent review and formal difficulty calibration are outstanding. There is no external quality score or author assessment.
