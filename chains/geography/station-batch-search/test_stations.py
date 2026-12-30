"""Independent public checks for station-batch-search."""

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
            assert 0 < metric.loss(pred, y) <= 1
            reject(metric.loss, pred[:-1] + [pred[0]], y)
            reject(metric.loss, pred[:-1], y)
            points = y["sites"].copy()
            queries = y["queries"].copy()
            if points.shape[1] == 4:
                points[:, 3] *= x["elevation_weight"]
                queries[:, 3] *= x["elevation_weight"]
            dist = np.sum((points[None, :, :] - queries[:, None, :]) ** 2, axis=2).min(
                1
            )
            w = x["width"]
            counts = np.zeros(len(queries), int)
            for j in range(0, len(pred), w):
                slab = points[pred[j : j + w]]
                gap = np.maximum(
                    0, np.maximum(slab.min(0) - queries, queries - slab.max(0))
                )
                counts += len(slab) * (np.sum(gap**2, axis=1) <= dist + 1e-9)
            np.testing.assert_array_equal(counts, metric.audit(pred, y))
            p = np.deg2rad(np.array([179.9, -179.9, 10.0, 179.9]))
            xyz = np.c_[np.cos(p), np.sin(p), np.zeros(len(p))]
            edge = {
                "sites": xyz,
                "queries": xyz[:1],
                "width": 1,
                "elevation_weight": 0.0,
            }
            assert metric.audit([0, 2, 1, 3], edge).tolist() == [2]
            assert np.linalg.norm(xyz[0] - xyz[1]) < 0.01
        print(n, len(rows), "validation cases passed")


if __name__ == "__main__":
    for node in "abc":
        run(node)
