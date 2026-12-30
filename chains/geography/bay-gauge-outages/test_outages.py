"""Check public indexing, gauge isolation and datum equivariance."""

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


def check(n, width):
    with tempfile.TemporaryDirectory() as tmp:
        package = export(n, Path(tmp) / "public")
        code = package / "assets/prior_code"
        solver = local("solver", code)
        loss = local("measure", code).loss
        rows = local("records", code).load(package / "assets/data", "validation")
        for r in rows:
            x, y = r["x"], r["y"]
            assert ("neighbor" in x) == (n == "c")
            assert x["width"] == len(y) == width
            grid, keep = solver.time_grid(x)
            h = x["offset"]
            np.testing.assert_array_equal(grid[~keep], np.arange(h, h + width))
            assert len(x["levels"]) + width == x["hours"] == 912
            assert np.isclose(loss((y + 0.001).tolist(), y), 1.0)
            base = solver.estimate(x, {})
            shifted = solver.estimate(dict(x, levels=x["levels"] + 0.35), {})
            np.testing.assert_allclose(
                shifted, np.asarray(base) + 0.35, atol=1e-8, rtol=0.0
            )
            try:
                loss(base + [0.0], y)
            except ValueError:
                pass
            else:
                raise AssertionError("extra height accepted")


if __name__ == "__main__":
    for n, w in zip("abc", (12, 72, 168)):
        check(n, w)
    print("All 18 windows passed.")
