"""Visible-only metric. Use on predictions for the labeled public development split."""

import json
import math
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

MIN_KCAL_MOL = -40.0
MAX_KCAL_MOL = 20.0
MAX_BYTES = 8 * 1024 * 1024


def unique_pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate JSON field: {key}")
        result[key] = value
    return result


def score_predictions(targets, seeds, filename):
    filename = Path(filename)
    if filename.stat().st_size > MAX_BYTES:
        raise ValueError("Prediction file exceeds 8 MiB limit")
    data = json.loads(filename.read_text(encoding="utf-8"), object_pairs_hook=unique_pairs)
    if type(data) is not dict or set(data) != {"records"} or type(data["records"]) is not list:
        raise ValueError("Top-level JSON must contain only the 'records' list")
    wanted = {(int(s), k) for s in seeds for k in targets}
    errors = {int(s): defaultdict(list) for s in seeds}
    for row in data["records"]:
        if type(row) is not dict or set(row) != {"seed", "sample_id", "prediction"}:
            raise ValueError("Each record must contain exactly seed, sample_id, and prediction")
        s, k, pred = row["seed"], row["sample_id"], row["prediction"]
        if type(s) is not int or type(k) is not str or (s, k) not in wanted:
            raise ValueError("Duplicate, unregistered, or malformed (seed, sample_id)")
        if type(pred) not in (int, float) or not math.isfinite(pred) or not (MIN_KCAL_MOL <= pred <= MAX_KCAL_MOL):
            raise ValueError(f"Prediction must be a finite number in [{MIN_KCAL_MOL}, {MAX_KCAL_MOL}] kcal/mol")
        wanted.remove((s, k))
        t = targets[k]
        errors[s][t["cluster"]].append(float((float(pred) - float(t["expt_kcal_mol"])) ** 2))
    if wanted:
        raise ValueError(f"Incomplete predictions: {len(wanted)} missing (seed, sample_id) entries")
    return {
        str(int(s)): float(np.sqrt(np.mean([np.mean(vals) for vals in errors[int(s)].values()])))
        for s in seeds
    }


def visible(root, filename):
    root = Path(root)
    targets = json.loads((root / "assets" / "validation_targets.json").read_text(encoding="utf-8"))["labels"]
    seeds = json.loads((root / "protocol.json").read_text(encoding="utf-8"))["seeds"]
    return score_predictions(targets, seeds, filename)


if __name__ == "__main__":
    print(json.dumps(visible(Path(__file__).resolve().parent, Path(sys.argv[1])), sort_keys=True))
