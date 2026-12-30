"""Independent public checks for dual-working-sets."""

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
            assert metric.loss(pred, y) >= 0
            assert np.linalg.eigvalsh(x["gram"]).min() > 0
            i = int(np.argmax(x["labels"]))
            j = int(np.argmin(x["labels"]))
            gram = x["gram"]
            h = gram[i, i] + gram[j, j] - 2 * gram[i, j]
            u = min(2 / h, x["penalties"][i], x["penalties"][j])
            gain, spent, steps = metric.replay(
                [[i, j]], dict(x, budget=1, cache_rows=0)
            )
            assert steps == spent == 1 and np.isclose(gain, 2 * u - 0.5 * u * u * h)
            _, spent, steps = metric.replay(
                [[i, j]] * 8, dict(x, budget=8, cache_rows=4)
            )
            assert (spent, steps) == (8, 2)
            reject(metric.loss, [[i, i]] + pred[1:], y)
            reject(metric.loss, pred[:-1], y)
            reject(metric.loss, [[False, 1]] + pred[1:], y)
        print(n, len(rows), "validation cases passed")


if __name__ == "__main__":
    for node in "abc":
        run(node)
