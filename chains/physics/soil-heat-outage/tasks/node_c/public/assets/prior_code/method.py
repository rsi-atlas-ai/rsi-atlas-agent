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


def local_wave(top, mid):
    """Fit one response time from within-week changes, allowing unknown level."""
    waves = []
    errors = []
    for k in np.geomspace(0.10, 1.9, 18):
        field = response(top, k)
        residual = field[:, 48:168] - mid[:, 48:]
        errors.append(np.var(residual, axis=1))
        waves.append(field)
    # Shrink toward the central range for an almost flat calibration trace.
    score = np.stack(errors) + 0.003 * np.linspace(-1, 1, len(errors))[:, None] ** 2
    return np.stack(waves)[np.argmin(score, axis=0), np.arange(len(mid))]


def features(rows):
    top, mid = traces(rows)
    wave = local_wave(top, mid)
    anchor = wave[:, -24:]
    residual = mid - wave[:, :168]
    # Calibrated level, slow drift and a fast response mismatch. The mean
    # correction is not assumed to persist unchanged for an entire outage.
    blocks = [residual[:, -h:].mean(axis=1)[:, None] for h in (24, 72, 120)]
    blocks += [
        top[:, -h:].mean(axis=1)[:, None] - mid[:, -48:].mean(axis=1)[:, None]
        for h in (24, 72, 168)
    ]
    blocks += [top[:, -24:] - anchor, anchor - anchor.mean(axis=1, keepdims=True)]
    return anchor, np.stack(np.broadcast_arrays(*blocks), axis=-1)


def regress(rows, y, weights):
    anchor, features0 = features(rows)
    mat = features0.reshape(-1, features0.shape[2])
    w = np.repeat(weights / 24, 24)
    target = (y - anchor).ravel()
    gram = (mat.T * w) @ mat
    coeff = np.linalg.solve(gram + 0.01 * np.eye(len(gram)), (mat.T * w) @ target)
    return {"coefficients": coeff.tolist()}


def fitted(rows, model):
    anchor, x = features(rows)
    return anchor + x @ np.array(model["coefficients"])


def calibrate(rows, y, weights):
    return regress(rows, y, weights)


def predict(rows, model):
    return fitted(rows, model)
