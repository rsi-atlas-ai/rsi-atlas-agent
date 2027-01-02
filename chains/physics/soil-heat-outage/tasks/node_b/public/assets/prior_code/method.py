"""Only one public station panel at a time. No station labels at inference."""

import random
from collections import Counter
from functools import lru_cache
from math import erfc, sqrt

import numpy as np


def panel(rows, labels, seed):
    sites = sorted({r["site"] for r in labels.values()})
    random.Random(seed).shuffle(sites)
    keep = set(sites[: max(1, 4 * len(sites) // 5)])
    selected = [r for r in rows if labels[r["sample_id"]]["site"] in keep]
    labs = [labels[r["sample_id"]] for r in selected]
    count = Counter(t["site"] for t in labs)
    weights = np.array([1.0 / (len(count) * count[t["site"]]) for t in labs])
    return selected, np.array([t["target"] for t in labs]), weights


def traces(rows):
    top = np.array([r["upper"] for r in rows], float)
    mid = np.array([r["history"] for r in rows], float)
    return top, mid


def loss(residual, weights):
    return float(np.sqrt(weights @ np.mean(residual**2, axis=1)))


def fit(rows, labels, seed):
    samples, y, weights = panel(rows, labels, seed)
    return calibrate(samples, y, weights)


@lru_cache(maxsize=512)
def impulse(size, alpha, distance=0.15):
    """Hourly increments of the unit step response for the heat equation."""
    return np.diff(
        [0.0]
        + [erfc(distance / sqrt(4 * 0.0036 * alpha * h)) for h in range(1, size + 1)]
    )


def through(top, kernel):
    """Convolution with a constant prehistory, using no later samples."""
    pre = top[:, :24].mean(axis=1, keepdims=True)
    series = [np.convolve(row, kernel)[: len(row)] for row in top - pre]
    return pre + np.array(series)


def response(top, alpha):
    return through(top, impulse(top.shape[1], alpha))


def fluctuations(x):
    """Remove the daily mean on the last five complete paired days."""
    days = x[:, 48:168].reshape(len(x), 5, 24)
    return days - days.mean(axis=2, keepdims=True)


def predict(rows, model):
    top, mid = traces(rows)
    heat = response(top, model["alpha"])
    # Estimate the local amplitude ratio, shrinking toward 1 on flat days.
    f, y = fluctuations(heat), fluctuations(mid)
    scale = (np.mean(f * y, axis=(1, 2)) + 0.01) / (np.mean(f * f, axis=(1, 2)) + 0.01)
    scale = np.clip(scale[:, None], 0.25, 2)
    yesterday, today = heat[:, 144:168], heat[:, -24:]
    previous_level = mid[:, -24:].mean(axis=1, keepdims=True)
    level = today.mean(axis=1, keepdims=True) + (mid[:, -24:] - yesterday).mean(
        axis=1, keepdims=True
    )
    shape = scale * (today - today.mean(axis=1, keepdims=True))
    end = previous_level + scale * (
        yesterday[:, -1:] - yesterday.mean(axis=1, keepdims=True)
    )

    # The last reading and the level trend carry different memory times.
    skipped = top.shape[1] - 168 - 24
    age = skipped + np.arange(1, 25)
    trend = (scale - 1) * (today - yesterday).mean(axis=1, keepdims=True)
    level += 0.5 * np.exp(-skipped / 48) * trend
    return level + shape + (mid[:, -1:] - end) * np.exp(-age / 8)


def calibrate(rows, y, weights):
    trials = [{"alpha": float(k)} for k in np.geomspace(0.08, 2.0, 22)]
    return min(trials, key=lambda m: loss(predict(rows, m) - y, weights))
