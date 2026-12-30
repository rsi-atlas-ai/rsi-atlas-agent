"""Score all original pixels, including unobserved ones, in 8-bit intensity units."""

import math

import numpy as np


def loss(pred, truth):
    if type(pred) is not list or len(pred) != 4096:
        raise ValueError("An estimate must describe the full patch")
    if any(
        type(x) not in (int, float) or not math.isfinite(x) or x < 0 or x > 1
        for x in pred
    ):
        raise ValueError("Invalid intensity")
    return float(
        255 * np.sqrt(np.mean((np.asarray(pred).reshape(64, 64) - truth) ** 2))
    )
