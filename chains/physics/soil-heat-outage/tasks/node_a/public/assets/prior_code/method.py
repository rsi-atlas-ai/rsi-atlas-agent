"""Only one public station panel at a time. No station labels at inference."""

import random
from collections import Counter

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


def curve(upper, history, model, *, initial=True):
    """One relaxation time shared across sites, one gain per paired week."""
    decay = np.exp(-1.0 / model["hours"])
    shallow = upper[:, 24:] - upper[:, :-24]
    deep = history[:, 24:] - history[:, :-24]

    # Estimate the response on the paired period only. Discard the first
    # day of the filter trace to reduce dependence on its initial condition.
    filtered = shallow[:, :144].copy()
    for i in range(1, 144):
        filtered[:, i] = decay * filtered[:, i - 1] + (1 - decay) * filtered[:, i]
    x = filtered[:, 24:]
    gain = ((x * deep[:, 24:]).sum(axis=1) + 1) / ((x * x).sum(axis=1) + 1)

    # Evolve the change relative to the same hour on the previous day.
    state = deep[:, -1] if initial else np.zeros(len(deep))
    result = []
    for h, delta in enumerate(shallow[:, 144:].T):
        state = decay * state + (1 - decay) * gain * delta
        result.append(history[:, 144 + h] + state)
    return np.stack(result, axis=1)


def predict_now(upper, history, model):
    """One estimate per episode, issued at the end of the last supplied hour."""
    return curve(upper, history, model)[:, -1]


def predict(rows, model):
    """Batched training shortcut. The submission driver issues one hour at a time."""
    return curve(*traces(rows), model)


def calibrate(rows, y, weights, *, initial=True):
    upper, history = traces(rows)
    grid = [{"hours": float(h)} for h in np.geomspace(1, 48, 24)]

    def score(trial):
        return loss(curve(upper, history, trial, initial=initial) - y, weights)

    return min(grid, key=score)
