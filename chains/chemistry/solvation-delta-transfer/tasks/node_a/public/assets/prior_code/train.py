"""Fit the two registered training panels. Validation molecules never enter the fit."""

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
        raise ValueError("Need exactly one target record per training molecule")
    fit = {str(seed): method.fit(rows, labels, seed) for seed in seeds}
    (Path(os.environ["PC_OUT"]) / "model.json").write_text(
        json.dumps(fit, allow_nan=False, sort_keys=True) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main()
