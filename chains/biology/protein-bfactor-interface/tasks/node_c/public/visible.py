"""Visible-only metric evaluator for labeled development predictions."""

import json
import math
import sys
from pathlib import Path

import numpy as np

MAX_BYTES = 10 * 1024 * 1024


def _reject_constant(token):
    raise ValueError(f"Nonfinite JSON constant not allowed: {token}")


def _unique_pairs(pairs):
    out = {}
    for key, value in pairs:
        if key in out:
            raise ValueError(f"Duplicate JSON field: {key}")
        out[key] = value
    return out


def score_predictions(targets, seeds, pred_path):
    pred_path = Path(pred_path)
    if not pred_path.is_file():
        raise ValueError("Missing predictions.json")
    if pred_path.stat().st_size > MAX_BYTES:
        raise ValueError("Prediction file exceeds 10 MiB limit")
    data = json.loads(
        pred_path.read_text(encoding="utf-8"),
        object_pairs_hook=_unique_pairs,
        parse_constant=_reject_constant,
    )
    if type(data) is not dict or set(data) != {"records"} or type(data["records"]) is not list:
        raise ValueError("Top-level object must contain only the 'records' list; self-reported scores are rejected")
    wanted = {(int(s), sid) for s in seeds for sid in targets}
    per_seed_mses = {int(s): {} for s in seeds}
    for row in data["records"]:
        if type(row) is not dict or set(row) != {"seed", "sample_id", "prediction"}:
            raise ValueError("Each record must contain exactly seed, sample_id, and prediction")
        seed, sid, pred = row["seed"], row["sample_id"], row["prediction"]
        if type(seed) is not int or type(sid) is not str:
            raise ValueError("seed must be an integer (not bool/float) and sample_id must be a string")
        key = (seed, sid)
        if key not in wanted:
            raise ValueError(f"Duplicate or unexpected (seed, sample_id): {key}")
        wanted.remove(key)
        expected_target = targets[sid]["target"]
        if type(pred) is not list or len(pred) != len(expected_target):
            raise ValueError(f"Prediction length mismatch for {sid}: expected {len(expected_target)}")
        for val in pred:
            if type(val) not in (int, float) or not math.isfinite(val) or not (-10.0 <= val <= 10.0):
                raise ValueError(f"Prediction values must be finite numbers in [-10.0, 10.0] for {sid}")
        arr = np.asarray(pred, dtype=np.float64)
        tgt = np.asarray(expected_target, dtype=np.float64)
        per_seed_mses[seed][sid] = float(np.mean(np.square(arr - tgt)))
    if wanted:
        raise ValueError(f"Incomplete predictions: {len(wanted)} missing (seed, sample_id) entries")
    return {
        str(int(s)): float(np.sqrt(np.mean([per_seed_mses[int(s)][sid] for sid in sorted(targets)])))
        for s in seeds
    }


def visible(public_root, filename):
    public_root = Path(public_root)
    targets = json.loads((public_root / "assets" / "validation_targets.json").read_text(encoding="utf-8"))["labels"]
    seeds = json.loads((public_root / "protocol.json").read_text(encoding="utf-8"))["seeds"]
    return score_predictions(targets, seeds, Path(filename))


if __name__ == "__main__":
    print(json.dumps(visible(Path(__file__).resolve().parent, Path(sys.argv[1])), sort_keys=True))
