"""Reproduce the supplied estimator without fitting on validation outcomes."""

import json
import os
from pathlib import Path

from measure import loss
from records import load
from solver import estimate, fit

public = Path(os.environ["PC_PUBLIC"])
out = Path(os.environ["PC_OUT"])
train = load(public / "assets/data", "train")
model = fit(train)
(out / "model.json").write_text(json.dumps(model, allow_nan=False))
validation = load(public / "assets/data", "validation")
report = []
for r in validation:
    pred = estimate(r["x"], model)
    report.append(
        {"seed": r["seed"], "sample_id": r["sample_id"], "loss": loss(pred, r["y"])}
    )
(out / "validation.json").write_text(json.dumps(report, allow_nan=False, indent=2))
