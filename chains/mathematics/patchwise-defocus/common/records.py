"""Numeric sidecars are optional. Object arrays and pickle are never read."""

import json
from pathlib import Path

import numpy as np


def load(directory, split):
    path = Path(directory) / (split + ".json")
    data = json.loads(path.read_text())
    sidecar = path.with_suffix(".npz")
    if sidecar.exists():

        def unpack(x):
            if isinstance(x, dict):
                if set(x) == {"tensor"}:
                    return arrays[x["tensor"]]
                return {k: unpack(v) for k, v in x.items()}
            if isinstance(x, list):
                return [unpack(v) for v in x]
            return x

        with np.load(sidecar, allow_pickle=False) as arrays:
            data = unpack(data)
    return data
