"""Predict aqueous hydration free energy independently per molecule and panel."""

import json
import os
from pathlib import Path

import method


def main():
    rows = json.loads((Path(os.environ["PC_INPUTS"]) / "inputs.json").read_text(encoding="utf-8"))["samples"]
    models = json.loads((Path(os.environ["PC_TRAINED"]) / "model.json").read_text(encoding="utf-8"))
    protocol = json.loads((Path(os.environ["PC_PUBLIC"]) / "protocol.json").read_text(encoding="utf-8"))
    records = []
    for seed in protocol["seeds"]:
        values = method.predict(rows, models[str(seed)])
        for row, value in zip(rows, values, strict=True):
            records.append(
                {
                    "seed": int(seed),
                    "sample_id": row["sample_id"],
                    "prediction": float(value),
                }
            )
    path = Path(os.environ["PC_OUT"]) / "predictions.json"
    path.write_text(json.dumps({"records": records}, allow_nan=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
