"""Decode one retrospective terminal day per episode and panel."""

import json
import os
from pathlib import Path

import method


def main():
    rows = json.loads((Path(os.environ["PC_INPUTS"]) / "inputs.json").read_text())[
        "samples"
    ]
    models = json.loads((Path(os.environ["PC_TRAINED"]) / "model.json").read_text())
    protocol = json.loads((Path(os.environ["PC_PUBLIC"]) / "protocol.json").read_text())
    records = []
    for seed in protocol["seeds"]:
        values = method.predict(rows, models[str(seed)])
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
