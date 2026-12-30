"""Generate one prediction for each requested seed and instance."""

import json
import os
from pathlib import Path

from records import load
from solver import estimate

model = json.loads((Path(os.environ["PC_TRAINED"]) / "model.json").read_text())
rows = load(Path(os.environ["PC_INPUTS"]), "inputs")
result = []
for r in rows:
    if "y" in r:
        raise ValueError("Unexpected target")
    result.append(
        {
            "seed": r["seed"],
            "sample_id": r["sample_id"],
            "prediction": estimate(r["x"], model),
        }
    )
(Path(os.environ["PC_OUT"]) / "predictions.json").write_text(
    json.dumps({"records": result}, allow_nan=False)
)
