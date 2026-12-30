"""Check public fixed-design mechanics on the three independent exports."""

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


def check(n):
    with tempfile.TemporaryDirectory() as tmp:
        root = export(n, Path(tmp) / "inputs")
        code = root / "assets/prior_code"
        solver = local("solver", code)
        loss = local("measure", code).loss
        rows = local("records", code).load(root / "assets/data", "validation")
        for r in rows:
            x = r["x"]
            assert len(x["known"]) == (5 if n == "a" else 0)
            assert x["values"].shape == (4096,)
            assert np.all((x["values"] >= 0) & (x["values"] <= 100))
            assert 0 <= r["y"] <= 100
        x = rows[0]["x"]
        matrix = np.array(solver.columns(x["design_key"]))
        assert matrix.shape == (64, 4096)
        assert np.all(np.abs(matrix) <= 1)
        assert solver.estimate(dict(x, values=np.full(4096, 2.5)), {}) == 2.5
        assert loss(3.0, 1.0) == 4.0
        for value in (True, float("inf"), float("nan"), [1.0]):
            try:
                loss(value, 1.0)
            except ValueError:
                continue
            raise AssertionError("invalid scalar accepted")


if __name__ == "__main__":
    for n in "abc":
        check(n)
    print("Three exported designs checked.")
