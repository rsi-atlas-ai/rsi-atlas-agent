"""Check metric units and rotational consistency for the three public starters."""

import importlib.util
import json
import tempfile
from pathlib import Path

import numpy as np
from bundle import export


def module(path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def rotate(x):
    # A cyclic permutation is a proper rotation. It preserves handedness.
    return np.roll(np.asarray(x).reshape(-1, 3), 1, axis=1).ravel().tolist()


def check(node):
    with tempfile.TemporaryDirectory() as tmp:
        root = export(node, Path(tmp) / "public")
        solver = module(root / "assets/prior_code/solver.py")
        loss = module(root / "assets/prior_code/measure.py").loss
        assert abs(loss([0, 0, 0, 1 / 86400, 0, 0], [0] * 6) - 1) < 1e-14
        assert loss([3, 4, 0, 0, 0, 0], [0] * 6) == 5
        row = json.loads((root / "assets/data/validation.json").read_text())[0]
        x = row["x"]
        assert len(x.get("sun", [])) == {"a": 0, "b": 3, "c": 6}[node]
        assert ("pole" in x) == (node != "a")
        predicted = solver.estimate(x, {})
        rotated = {k: rotate(v) if k != "days" else v for k, v in x.items()}
        other = solver.estimate(rotated, {})
        assert loss(other, rotate(predicted)) < 1e-4
        try:
            loss(predicted[:-1], row["y"])
        except ValueError:
            pass
        else:
            raise AssertionError("Truncated arc was accepted")


if __name__ == "__main__":
    for n in "abc":
        check(n)
    print("All three node checks passed.")
