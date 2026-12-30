"""Parameter-free starter. Record development checks on the two public splits."""

import json
import os
from math import fsum, sqrt
from pathlib import Path

from design import solve_row
from solver import estimate


def main():
    public = Path(os.environ["PC_PUBLIC"])
    out = Path(os.environ["PC_OUT"])
    report = {}
    for split in ("train", "validation"):
        rows = json.loads((public / "assets" / "data" / (split + ".json")).read_text())
        errors = [solve_row(estimate, row) - row["integral"] for row in rows]
        report[split] = {
            "count": len(rows),
            "rmse": sqrt(fsum(e * e for e in errors) / len(rows)),
        }
    (out / "model.json").write_text(json.dumps({"fit": "per-instance"}))
    (out / "validation.json").write_text(json.dumps(report, allow_nan=False, indent=2))
    print(json.dumps(report, allow_nan=False))


if __name__ == "__main__":
    main()
