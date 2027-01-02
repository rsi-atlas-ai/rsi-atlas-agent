"""Visible-only metric. Use on predictions for the labeled development panel."""

import json
import math
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

TARGET_LEADS = ("V1", "V3", "V4", "V5", "V6")
WINDOW_SAMPLES = 200
MAX_BYTES = 10 * 1024 * 1024


def unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate JSON field")
        result[key] = value
    return result


def validate_waveform(pred):
    if type(pred) is not dict or set(pred) != set(TARGET_LEADS):
        raise ValueError("Prediction must map exactly {V1, V3, V4, V5, V6}")
    arr = np.empty((WINDOW_SAMPLES, len(TARGET_LEADS)), dtype=np.float64)
    for col, lead in enumerate(TARGET_LEADS):
        vals = pred[lead]
        if type(vals) is not list or len(vals) != WINDOW_SAMPLES:
            raise ValueError(f"Lead {lead} must contain exactly {WINDOW_SAMPLES} samples")
        for idx, v in enumerate(vals):
            if type(v) not in (int, float) or not math.isfinite(v) or not (-10.0 <= float(v) <= 10.0):
                raise ValueError(f"Lead {lead}[{idx}] must be finite in [-10.0, 10.0] mV")
            arr[idx, col] = float(v)
    return arr


def visible(root, filename):
    targets = json.loads((root / "assets" / "validation_targets.json").read_text(encoding="utf-8"))["labels"]
    seeds = json.loads((root / "protocol.json").read_text(encoding="utf-8"))["seeds"]
    if filename.stat().st_size > MAX_BYTES:
        raise ValueError("File too large")
    data = json.loads(filename.read_text(encoding="utf-8"), object_pairs_hook=unique)
    wanted = {(s, k) for s in seeds for k in targets}
    if type(data) is not dict or set(data) != {"records"} or type(data["records"]) is not list:
        raise ValueError("Pass only records")
    errors = {s: defaultdict(list) for s in seeds}
    for r in data["records"]:
        if type(r) is not dict or set(r) != {"seed", "sample_id", "prediction"}:
            raise ValueError("Invalid record")
        s, k = r["seed"], r["sample_id"]
        if type(s) is not int or type(k) is not str or (s, k) not in wanted:
            raise ValueError("Duplicate or unknown prediction")
        wanted.remove((s, k))
        pred_arr = validate_waveform(r["prediction"])
        t = targets[k]
        tgt_arr = np.column_stack([np.asarray(t["target"][ld], dtype=np.float64) for ld in TARGET_LEADS])
        errors[s][t["site"]].append(float(np.mean(np.square(pred_arr - tgt_arr))))
    if wanted:
        raise ValueError("Incomplete results")
    return {
        str(s): float(np.sqrt(np.mean([np.mean(es) for es in errors[s].values()])))
        for s in seeds
    }


if __name__ == "__main__":
    print(json.dumps(visible(Path(__file__).resolve().parent, Path(sys.argv[1])), sort_keys=True))
