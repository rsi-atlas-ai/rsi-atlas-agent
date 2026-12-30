"""Independent public checks for energy-corridors."""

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
            idle = [0.0] * 24
            assert np.isclose(metric.loss(idle, y), 1.0)
            assert metric.loss(pred, y) > 0
            assert abs(sum(pred)) < 1e-7
            q = np.asarray(pred)
            ratio = (((x["load"] + q) ** 2).sum(1) + x["wear"] * (q @ q)) / (
                x["load"] ** 2
            ).sum(1)
            assert np.isclose(metric.loss(pred, y), max(ratio))
            reject(metric.loss, [0.1] + idle[1:], y)
            reject(metric.loss, [x["rate"] + 1, -x["rate"] - 1] + idle[2:], y)
            reject(metric.loss, [0.2, 0.2, -0.2, -0.2] + idle[4:], dict(y, energy=0.55))
            reject(metric.loss, [False] + idle[1:], y)
        print(n, len(rows), "validation cases passed")


if __name__ == "__main__":
    for node in "abc":
        run(node)
