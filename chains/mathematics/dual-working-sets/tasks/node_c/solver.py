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
    K, g, lo, hi = data(obs)
    g = g.copy()
    a = np.zeros_like(g)
    out = []
    v = K.diagonal()
    curvature = np.maximum(v[:, None] + v[None, :] - 2 * K, 1e-14)
    for _ in range(obs["budget"]):
        gap = np.maximum(0, g[:, None] - g[None, :])
        steps = np.maximum(
            0,
            np.minimum(
                np.minimum((hi - a)[:, None], (a - lo)[None, :]), gap / curvature
            ),
        )
        gain = steps * (gap - 0.5 * steps * curvature)
        np.fill_diagonal(gain, -np.inf)
        i, j = map(int, np.unravel_index(gain.argmax(), gain.shape))
        out.append([i, j])
        move(a, g, K, lo, hi, i, j)
    return out


def fit(rows):
    """Parameter-free starter. No validation labels are used for estimation."""
    return {}
