"""Check the score using explicit dense factors on labeled public data."""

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


def dense(a, support):
    d = np.sqrt(a.diagonal())
    corr = a / np.outer(d, d)
    g = np.eye(len(a))
    for i, ids in enumerate(support):
        if ids:
            g[i, ids] = -np.linalg.solve(corr[np.ix_(ids, ids)], corr[ids, i])
    g /= np.sqrt(np.diag(g @ corr @ g.T))[:, None]
    product = g @ corr @ g.T
    sign, logdet = np.linalg.slogdet(product)
    assert sign > 0
    return np.log(np.trace(product) / len(a)) - logdet / len(a)


def reject(loss, pattern, truth):
    try:
        loss(pattern, truth)
    except ValueError:
        return
    raise AssertionError("an invalid pattern was accepted")


def check(n):
    with tempfile.TemporaryDirectory() as tmp:
        root = export(n, Path(tmp) / "inputs")
        code = root / "assets/prior_code"
        solver = local("solver", code)
        loss = local("measure", code).loss
        rows = local("records", code).load(root / "assets/data", "validation")
        for r in rows:
            x, y = r["x"], r["y"]
            a = x["matrix"]
            pattern = solver.estimate(x, {})
            np.testing.assert_allclose(
                loss(pattern, y), dense(a, pattern), atol=1.0e-7, rtol=0.0
            )
            reject(loss, [[0]] + pattern[1:], y)
            reject(loss, pattern[:-1], y)
            reject(loss, pattern, dict(y, budget=0))
            reject(loss, pattern, dict(y, cap=0))
            i = next(i for i, row in enumerate(pattern) if row)
            reject(loss, pattern[:i] + [[pattern[i][0]] * 2] + pattern[i + 1 :], y)
            reject(loss, pattern[:i] + [[False]] + pattern[i + 1 :], y)
            d = np.linspace(0.1, 2, len(a))
            np.testing.assert_allclose(
                loss(pattern, y),
                loss(pattern, dict(y, matrix=a * np.outer(d, d))),
                atol=1.0e-7,
                rtol=0.0,
            )


if __name__ == "__main__":
    for n in "abc":
        check(n)
    print("All 12 public block checks passed.")
