"""Replay ordered pair choices. Discard proposed scores, coefficients and caches."""

import numpy as np


def replay(pred, x):
    K = x["gram"]
    y = x["labels"]
    c = x["penalties"]
    n = len(y)
    if type(pred) is not list or len(pred) != x["budget"]:
        raise ValueError("one pair per tape slot")
    for p in pred:
        if (
            type(p) is not list
            or len(p) != 2
            or any(type(i) is not int or not 0 <= i < n for i in p)
            or p[0] == p[1]
        ):
            raise ValueError("invalid pair")
    a = np.zeros(n)
    low = np.minimum(y * c, 0.0)
    high = np.maximum(y * c, 0.0)
    clock = 0
    cache = []
    taken = 0
    for i, j in pred:
        cost = 1
        if x["cache_rows"]:
            cost += 3 * ((i not in cache) + (j not in cache))
        if clock + cost > x["budget"]:
            break
        clock += cost
        if x["cache_rows"]:
            cache = ([i, j] + [t for t in cache if t not in (i, j)])[: x["cache_rows"]]
        gradient = y - K @ a
        h = K[i, i] + K[j, j] - 2 * K[i, j]
        length = max(
            0.0, min((gradient[i] - gradient[j]) / h, high[i] - a[i], a[j] - low[j])
        )
        a[i] += length
        a[j] -= length
        taken += 1
    if abs(a.sum()) > 1e-8 or any(a > high + 1e-9) or any(a < low - 1e-9):
        raise ValueError("infeasible dual iterate")
    return float(y @ a - 0.5 * a @ K @ a), clock, taken


def loss(pred, truth):
    dual, _, _ = replay(pred, truth)
    upper = truth["upper"]
    if dual > upper + 1e-7:
        raise ValueError("bound failure")
    return max(0.0, 1 - dual / upper)
