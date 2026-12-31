# Verification summary

All three starters reproduced their development results in fresh isolated training and inference jobs. Both independent image builds yielded the same image identifier. [Development measurements](starter-development.csv) give per-label MAE and joint timing. The evaluator retained independent reference and control outcomes. 3 of the three starter comparisons met the proposed local numerical gates. Each comparison was repeated under the same fixed protocol.

The public package contains no hidden evaluation inputs, labels, target programs or raw evaluation transcripts. See [the resource note](README.md) for the limits of local verification. External review and formal calibration remain open.
