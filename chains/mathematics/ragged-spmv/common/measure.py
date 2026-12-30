"""Check both permutations and simulate the padded row slices."""

import numpy as np


def packing(pred, truth):
    ptr = truth["indptr"]
    n = len(ptr) - 1
    m = truth["cols"]
    if type(pred) is not list or len(pred) != 2:
        raise ValueError("two orders required")
    for p, size in zip(pred, [n, m]):
        if (
            type(p) is not list
            or len(p) != size
            or any(type(i) is not int for i in p)
            or sorted(p) != list(range(size))
        ):
            raise ValueError("invalid permutation")
    if not truth["movable"] and pred[1] != list(range(m)):
        raise ValueError("column order fixed")
    rows, cols = pred
    inverse = np.empty(m, dtype=int)
    inverse[cols] = np.arange(m)
    rhs = truth["rhs"][cols]
    restored = np.zeros_like(truth["expected"])
    width = truth["width"]
    sectors = slots = 0
    for start in range(0, n, width):
        rr = rows[start : start + width]
        k = max(ptr[i + 1] - ptr[i] for i in rr)
        values = np.zeros((width, k))
        ids = np.zeros((width, k), dtype=int)
        present = np.zeros((width, k), dtype=bool)
        for lane, row in enumerate(rr):
            first, last = ptr[row : row + 2]
            count = last - first
            values[lane, :count] = truth["values"][first:last]
            ids[lane, :count] = inverse[truth["indices"][first:last]]
            present[lane, :count] = True
        restored[rr] = np.einsum("ij,ijk->ik", values, rhs[ids])[: len(rr)]
        slots += int(k) * width
        sectors += np.unique(ids[present] // truth["sector"]).size
    if not np.allclose(restored, truth["expected"], atol=1.0e-9, rtol=1.0e-10):
        raise ValueError("matvec mismatch")
    return slots, int(sectors)


def loss(pred, truth):
    slots, reads = packing(pred, truth)
    return float((slots + truth["price"] * reads) / len(truth["values"]))
