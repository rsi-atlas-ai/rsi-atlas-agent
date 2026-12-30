"""Validate conservation and power bounds before scoring the worst daily ratio."""

from math import fsum, isfinite

import numpy as np


def loss(pred, truth):
    if (
        type(pred) is not list
        or len(pred) != 24
        or any(type(x) not in (int, float) or not isfinite(x) for x in pred)
    ):
        raise ValueError("24 finite hourly decisions required")
    if max(map(abs, pred)) > truth["rate"] + 1e-7 or abs(fsum(pred)) > 1.0e-7:
        raise ValueError("power or terminal energy violation")
    if any(abs(fsum(pred[:k])) > truth["energy"] / 2 + 1.0e-7 for k in range(1, 25)):
        raise ValueError("state outside bounds")
    load = truth["load"]
    q = np.asarray(pred)
    return float(
        np.max(
            (np.sum((load + q) ** 2, axis=1) + truth["wear"] * np.sum(q * q))
            / np.sum(load * load, axis=1)
        )
    )
