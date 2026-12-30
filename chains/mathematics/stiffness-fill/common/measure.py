"""Independent Schur-complement loss after unit-diagonal scaling."""

from math import fsum, log

import numpy as np


def loss(pred, truth):
    a = truth["matrix"]
    n = len(a)
    if type(pred) is not list or len(pred) != n:
        raise ValueError("one list per row required")
    adj = a != 0
    np.fill_diagonal(adj, False)
    if truth["hops"] == 2:
        adj = adj | (adj.astype(np.int32) @ adj > 0)
    count = 0
    terms = []
    for i, row in enumerate(pred):
        if type(row) is not list or len(row) > truth["cap"]:
            raise ValueError("row cap")
        count += len(row)
        if count > truth["budget"]:
            raise ValueError("global cap")
        if any(type(j) is not int or j < 0 or j >= i or not adj[i, j] for j in row):
            raise ValueError("bad edge")
        if len(set(row)) != len(row):
            raise ValueError("duplicate edge")
        if not row:
            continue
        sub = a[np.ix_(row, row)]
        scale = np.sqrt(sub.diagonal())
        w = a[i, row] / (scale * np.sqrt(a[i, i]))
        l = np.linalg.cholesky(sub / np.outer(scale, scale))
        t = np.linalg.solve(l, w)
        pivot = 1.0 - float(t @ t)
        if not 0 < pivot <= 1.0:
            raise ValueError("nonpositive pivot")
        terms.append(log(pivot))
    v = (fsum(terms) - truth["logdet"]) / n
    if not np.isfinite(v) or v < -1e-7:
        raise ValueError("invalid log condition measure")
    return max(0.0, v)
