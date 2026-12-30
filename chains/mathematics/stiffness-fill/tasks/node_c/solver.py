"""A support is a list of strictly earlier column indices for every row."""

import numpy as np


def neighbors(a, hops):
    edge = a != 0
    np.fill_diagonal(edge, False)
    graph = edge if hops == 1 else edge | (edge.astype(np.int32) @ edge > 0)
    return [np.flatnonzero(graph[i, :i]) for i in range(len(a))]


def estimate(obs, model):
    a = obs["matrix"]
    d = np.sqrt(a.diagonal())
    corr = a / np.outer(d, d)
    result = []
    for i, ids in enumerate(neighbors(a, obs["hops"])):
        if not len(ids):
            result.append([])
            continue
        j = int(ids[np.argmax(np.abs(corr[i, ids]))])
        row = [j]
        rest = ids[ids != j]
        if len(rest):
            # Conditional reduction after accounting for the first choice.
            c = corr[i, rest] - corr[i, j] * corr[j, rest]
            value = c * c / np.maximum(1.0 - corr[j, rest] ** 2, 1.0e-14)
            row.append(int(rest[np.argmax(value)]))
        result.append(row)
    return result


def fit(rows):
    """Parameter-free starter. No validation labels are used for estimation."""
    return {}
