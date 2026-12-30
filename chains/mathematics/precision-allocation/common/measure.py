"""Declared rounding model. The scalar output is decoded in float64 in every mode."""

import numpy as np


def pairwise(a):
    x = a
    while len(x) > 1:
        k = len(x) // 2
        y = x[: 2 * k : 2] + x[1 : 2 * k : 2]
        x = np.concatenate((y, x[-1:])) if len(x) % 2 else y
    return float(x[0])


def kernel(scores, values, mode):
    dtype = np.float32 if mode == 3 else np.float16
    w = np.exp(scores.astype(np.float64)).astype(dtype)
    v = values.astype(dtype)
    if mode == 2:
        v = v.astype(np.float32)
        w = w.astype(np.float32)
    num = w * v
    if mode == 0:
        return float(np.cumsum(num, dtype=np.float16)[-1]) / float(
            np.cumsum(w, dtype=np.float16)[-1]
        )
    return pairwise(num) / pairwise(w)


def check(plan, truth):
    if type(plan) is not list or len(plan) != len(truth["fee"]):
        raise ValueError("one choice per row")
    if any(type(m) is not int or m < 0 or m > truth["max_mode"] for m in plan):
        raise ValueError("invalid mode")
    if sum(bool(m) for m in plan) > truth["trees"]:
        raise ValueError("tree slots")
    cost = sum(max(m - 1, 0) * int(f) for m, f in zip(plan, truth["fee"]))
    if cost > truth["budget"]:
        raise ValueError("credit budget")
    result = []
    for i, m in enumerate(plan):
        n = int(truth["summary"][i, 0])
        value = kernel(truth["logits"][i, :n], truth["temperatures"][i, :n], m)
        if not np.isfinite(value):
            raise ValueError("nonfinite kernel output")
        result.append(value)
    return 1000 * (np.asarray(result) - truth["expected"])


def loss(pred, truth):
    return float(np.sqrt(np.mean(check(pred, truth) ** 2)))
