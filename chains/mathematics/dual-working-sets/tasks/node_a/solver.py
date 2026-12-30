"""Plan ordered transfers on the signed SVM dual."""

import numpy as np


def data(x):
    k = x["gram"]
    b = x["labels"]
    bounds = b * x["penalties"]
    return k, b, np.minimum(bounds, 0), np.maximum(bounds, 0)


def move(a, g, k, lo, hi, i, j):
    step = min(
        hi[i] - a[i],
        a[j] - lo[j],
        max(0.0, g[i] - g[j]) / max(1e-14, k[i, i] + k[j, j] - 2 * k[i, j]),
    )
    step = max(0.0, step)
    a[i] += step
    a[j] -= step
    g -= step * (k[:, i] - k[:, j])


def estimate(obs, model):
    _, y, _, _ = data(obs)
    pos = np.flatnonzero(y > 0)
    neg = np.flatnonzero(y < 0)
    return [
        [int(pos[t % len(pos)]), int(neg[t % len(neg)])] for t in range(obs["budget"])
    ]


def fit(rows):
    """Parameter-free starter. No validation labels are used for estimation."""
    return {}
