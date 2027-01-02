"""Visible-only metric. Use on predictions for the labeled development panel."""

import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np


def unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate JSON field")
        result[key] = value
    return result


def visible(root, filename):
    targets = json.loads((root / "assets" / "validation_targets.json").read_text())[
        "labels"
    ]
    seeds = json.loads((root / "protocol.json").read_text())["seeds"]
    if filename.stat().st_size > 8 * 1024 * 1024:
        raise ValueError("File too large")
    data = json.loads(filename.read_text(), object_pairs_hook=unique)
    wanted = {(s, k) for s in seeds for k in targets}
    if (
        type(data) is not dict
        or set(data) != {"records"}
        or type(data["records"]) is not list
    ):
        raise ValueError("Pass only records")
    errors = {s: defaultdict(list) for s in seeds}
    for r in data["records"]:
        if type(r) is not dict or set(r) != {"seed", "sample_id", "prediction"}:
            raise ValueError("Invalid record")
        s, k = r["seed"], r["sample_id"]
        if type(s) != int or type(k) is not str or (s, k) not in wanted:
            raise ValueError("Duplicate or unknown prediction")
        wanted.remove((s, k))
        z = r["prediction"]
        if (
            not isinstance(z, list)
            or len(z) != 24
            or not all(type(v) in (float, int) and -80 <= v <= 80 for v in z)
        ):
            raise ValueError(
                "Predictions must contain 24 finite temperatures in [-80,80]"
            )
        t = targets[k]
        errors[s][t["site"]].append(
            float(np.mean(np.square(np.subtract(z, t["target"]))))
        )
    if wanted:
        raise ValueError("Incomplete results")
    return {
        str(s): float(np.sqrt(np.mean([np.mean(es) for es in errors[s].values()])))
        for s in seeds
    }


if __name__ == "__main__":
    print(
        json.dumps(
            visible(Path(__file__).resolve().parent, Path(sys.argv[1])), sort_keys=True
        )
    )
