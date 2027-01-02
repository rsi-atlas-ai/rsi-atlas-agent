"""Fixed driver for A. Reconstruct hour h using measurements only through h."""

import json
import os
import sys
from importlib import import_module
from pathlib import Path

import numpy as np

# The upstream solver puts helpers under code/. The standalone starter
# keeps method.py beside these two entry points.
sys.path.insert(0, str(Path(__file__).resolve().parent / "code"))
method = import_module("method")


def issue(rows, model):
    upper = np.array([row["upper"] for row in rows], float)
    history = np.array([row["history"] for row in rows], float)
    hours = upper.shape[1] - 168
    if not 1 <= hours <= 24 or history.shape != (len(rows), 168):
        raise ValueError("Expected a paired week and one to 24 additional hours")
    values = []
    for h in range(1, hours + 1):
        prefix = upper[:, : 168 + h].copy()
        now = np.asarray(method.predict_now(prefix, history.copy(), model), dtype=float)
        if now.shape != (len(rows),) or not np.isfinite(now).all():
            raise ValueError("Return one finite temperature per episode")
        values.append(now.copy())
    return np.stack(values, axis=1)


def main():
    rows = json.loads((Path(os.environ["PC_INPUTS"]) / "inputs.json").read_text())[
        "samples"
    ]
    models = json.loads((Path(os.environ["PC_TRAINED"]) / "model.json").read_text())
    protocol = json.loads((Path(os.environ["PC_PUBLIC"]) / "protocol.json").read_text())
    records = []
    for seed in protocol["seeds"]:
        values = issue(rows, models[str(seed)])
        for row, day in zip(rows, values, strict=True):
            records.append(
                {
                    "seed": seed,
                    "sample_id": row["sample_id"],
                    "prediction": day.tolist(),
                }
            )
    path = Path(os.environ["PC_OUT"]) / "predictions.json"
    path.write_text(json.dumps({"records": records}, allow_nan=False) + "\n")


if __name__ == "__main__":
    main()
