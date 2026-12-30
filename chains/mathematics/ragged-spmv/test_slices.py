"""Independent public checks for ragged-spmv."""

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
            slots, sectors = metric.packing(pred, y)
            ptr = x["indptr"]
            w = x["width"]
            widths = np.diff(ptr)
            rank = np.argsort(pred[1])
            check_slots = check_sectors = 0
            for start in range(0, len(widths), w):
                ids = pred[0][start : start + w]
                check_slots += w * max(widths[i] for i in ids)
                check_sectors += len(
                    {
                        int(rank[j]) // x["sector"]
                        for i in ids
                        for j in x["indices"][ptr[i] : ptr[i + 1]]
                    }
                )
            assert (slots, sectors) == (check_slots, check_sectors)
            assert len(widths) % w and slots >= len(x["indices"])
            reject(metric.loss, [pred[0][1:], pred[1]], y)
            bad = [pred[0], pred[1][:-1] + [pred[1][0]]]
            reject(metric.loss, bad, y)
            reject(metric.loss, pred, dict(y, expected=y["expected"] + 100.0))
            if not x["movable"]:
                reject(metric.loss, [pred[0], pred[1][::-1]], y)
        print(n, len(rows), "validation cases passed")


if __name__ == "__main__":
    for node in "abc":
        run(node)
