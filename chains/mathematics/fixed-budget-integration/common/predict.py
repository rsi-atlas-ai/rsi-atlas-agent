"""A prediction is a finite integral estimate, never a score."""

import json
import os
from pathlib import Path

from design import solve_row
from solver import estimate


def main():
    inputs = Path(os.environ["PC_INPUTS"])
    trained = Path(os.environ["PC_TRAINED"])
    out = Path(os.environ["PC_OUT"])
    if json.loads((trained / "model.json").read_text()) != {"fit": "per-instance"}:
        raise ValueError("Unexpected starter artifact")
    rows = json.loads((inputs / "inputs.json").read_text())
    records = [
        {
            "seed": r["seed"],
            "sample_id": r["sample_id"],
            "prediction": solve_row(estimate, r),
        }
        for r in rows
    ]
    (out / "predictions.json").write_text(
        json.dumps({"records": records}, allow_nan=False)
    )


if __name__ == "__main__":
    main()
