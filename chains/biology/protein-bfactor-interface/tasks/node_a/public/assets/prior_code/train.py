"""Fit the two registered protein-family panels. Validation labels never enter the fit."""

import json
import os
from pathlib import Path

import method


def main():
    public = Path(os.environ["PC_PUBLIC"])
    assets = public / "assets"
    rows = json.loads((assets / "train.json").read_text(encoding="utf-8"))["samples"]
    labels = json.loads((assets / "train_targets.json").read_text(encoding="utf-8"))["labels"]
    seeds = json.loads((public / "protocol.json").read_text(encoding="utf-8"))["seeds"]
    if {row["sample_id"] for row in rows} != set(labels) or len(rows) != len(labels):
        raise ValueError("Need exactly one label record per training protein")
    fitted = {str(seed): method.fit(rows, labels, seed) for seed in seeds}
    out_path = Path(os.environ["PC_OUT"]) / "model.json"
    out_path.write_text(json.dumps(fitted, indent=2, sort_keys=True, allow_nan=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
