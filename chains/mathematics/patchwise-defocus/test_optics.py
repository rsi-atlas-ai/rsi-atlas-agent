"""Check the camera convention and public starter interfaces."""

import importlib.util
import tempfile
from pathlib import Path

import numpy as np
from bundle import export
from scipy.ndimage import gaussian_filter


def local(name, folder):
    spec = importlib.util.spec_from_file_location(name, folder / (name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def check(n):
    with tempfile.TemporaryDirectory() as tmp:
        package = export(n, Path(tmp) / "inputs")
        code = package / "assets/prior_code"
        solver = local("solver", code)
        loss = local("measure", code).loss
        rows = local("records", code).load(package / "assets/data", "validation")
        for r in rows:
            x, y = r["x"], r["y"]
            assert y.shape == (64, 64)
            assert loss(y.ravel().tolist(), y) == 0
            assert loss(y.T.ravel().tolist(), y) > 0
            assert ("blend" in x) == (n == "c")
            mask = x["valid"]
            assert mask.dtype == np.bool_ and (mask.all() == (n == "a"))
            assert not x["observed"][~mask].any()
            h = solver.spectrum(y.shape, x["sigma"])
            f = np.fft.ifft2(h * np.fft.fft2(y)).real
            np.testing.assert_allclose(
                f, gaussian_filter(y, x["sigma"], mode="wrap", truncate=4), atol=1.0e-12
            )
            c = dict(x, observed=0.5 * mask)
            estimate = solver.estimate(c, {})
            np.testing.assert_allclose(estimate, 0.5, atol=1e-5, rtol=0.0)
            try:
                loss([0.0] * 4095 + [1.1], y)
            except ValueError:
                pass
            else:
                raise AssertionError("out-of-range intensity accepted")


if __name__ == "__main__":
    for n in "abc":
        check(n)
    print("All 24 validation patches passed.")
