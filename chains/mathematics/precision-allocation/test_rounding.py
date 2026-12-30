"""Independent public checks for precision-allocation."""

import importlib.util
import tempfile
from pathlib import Path

import numpy as np
from bundle import export


def local(name, folder):
    spec = importlib.util.spec_from_file_location(name, folder / (name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def reject(loss, value, target):
    try:
        loss(value, target)
    except ValueError:
        return
    raise AssertionError("invalid output accepted")


def run(n):
    with tempfile.TemporaryDirectory() as tmp:
        root = export(n, Path(tmp) / "inputs")
        code = root / "assets/prior_code"
        solver = local("solver", code)
        metric = local("measure", code)
        rows = local("records", code).load(root / "assets/data", "validation")
        for r in rows:
            x, y = r["x"], r["y"]
            pred = solver.estimate(x, {})
            assert np.isfinite(metric.loss(pred, y))
            assert np.isclose(
                metric.pairwise(np.array([1.0, 2.0, 3.0, 4.0, 5.0], np.float16)), 15.0
            )
            for m in range(4):
                assert metric.kernel(np.zeros(7), np.full(7, 3.0), m) == 3.0
            reject(metric.loss, [True] + pred[1:], y)
            reject(metric.loss, pred[:-1], y)
            reject(metric.loss, [4] * 24, y)
            if n == "a":
                reject(metric.loss, [1] * 24, y)
            else:
                reject(metric.loss, [2] * 24, y)
            copy = dict(y, temperatures=y["temperatures"].copy())
            for i, k in enumerate(y["summary"][:, 0].astype(int)):
                copy["temperatures"][i, k:] = 999.0
            assert metric.loss(pred, y) == metric.loss(pred, copy)
        print(n, len(rows), "validation cases passed")


if __name__ == "__main__":
    for node in "abc":
        run(node)
