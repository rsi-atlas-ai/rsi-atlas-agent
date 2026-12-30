"""Check exact nearest distances before counting point comparisons."""

import numpy as np


def audit(order, truth):
    p = truth["sites"].copy()
    q = truth["queries"].copy()
    n = len(p)
    if (
        type(order) is not list
        or len(order) != n
        or any(type(i) is not int for i in order)
        or sorted(order) != list(range(n))
    ):
        raise ValueError("the packing must be a bijection on the rows")
    if p.shape[1] == 4:
        p[:, 3] *= truth["elevation_weight"]
        q[:, 3] *= truth["elevation_weight"]
    w = truth["width"]
    # A finite data-independent bound is computed for each box. The final box
    # contains exactly the remaining points, with no copied or padded records.
    chunks = [order[i : i + w] for i in range(0, n, w)]
    lo = np.stack([p[j].min(axis=0) for j in chunks])
    hi = np.stack([p[j].max(axis=0) for j in chunks])
    gap = np.maximum(0, np.maximum(lo - q[:, None, :], q[:, None, :] - hi))
    bounds = np.sum(gap**2, axis=2)
    truth_dist = np.sum((p - q[:, None, :]) ** 2, axis=2).min(axis=1)
    counts = []
    for z, b, target in zip(q, bounds, truth_dist):
        best = float("inf")
        count = 0
        for idx in np.argsort(b, kind="stable"):
            if b[idx] > best + 1.0e-9:
                break
            block = p[chunks[idx]]
            best = min(best, float(np.sum((block - z) ** 2, axis=1).min()))
            count += len(block)
        if not np.isclose(best, target, atol=1.0e-8, rtol=1.0e-12):
            raise ValueError("pruning changed a nearest distance")
        counts.append(count)
    return np.array(counts)


def loss(pred, truth):
    return float(audit(pred, truth).mean() / len(truth["sites"]))
