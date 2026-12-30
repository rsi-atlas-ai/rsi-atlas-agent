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
    norm = a / np.outer(d, d)
    return [
        sorted(map(int, ids), key=lambda j: (-abs(norm[i, j]), j))[:2]
        for i, ids in enumerate(neighbors(a, 1))
    ]


def fit(rows):
    """Parameter-free starter. No validation labels are used for estimation."""
    return {}
