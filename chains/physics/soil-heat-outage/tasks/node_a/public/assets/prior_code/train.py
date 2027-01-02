"""Fit the two registered panels. Validation outcomes never enter the fit."""

import json
import os
import sys
from importlib import import_module
from pathlib import Path

# The upstream solver puts helpers under code/. The standalone starter
# keeps method.py beside these two entry points.
sys.path.insert(0, str(Path(__file__).resolve().parent / "code"))
method = import_module("method")


def main():
    public = Path(os.environ["PC_PUBLIC"])
    assets = public / "assets"
    rows = json.loads((assets / "train.json").read_text())["samples"]
    labels = json.loads((assets / "train_targets.json").read_text())["labels"]
    seeds = json.loads((public / "protocol.json").read_text())["seeds"]
    if {row["sample_id"] for row in rows} != set(labels) or len(rows) != len(labels):
        raise ValueError("Need one label per training episode")
    fit = {str(seed): method.fit(rows, labels, seed) for seed in seeds}
    (Path(os.environ["PC_OUT"]) / "model.json").write_text(
        json.dumps(fit, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    main()
