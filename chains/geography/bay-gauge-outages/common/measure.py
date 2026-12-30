"""One outage contributes one RMSE in mm regardless of its duration."""

import math


def loss(pred, truth):
    if type(pred) is not list or len(pred) != len(truth):
        raise ValueError("Expected one finite height per missing hour")
    if any(
        type(x) not in (int, float) or not math.isfinite(x) or abs(x) > 50 for x in pred
    ):
        raise ValueError("Invalid water level in metres")
    return 1000 * math.sqrt(
        math.fsum((v - float(w)) ** 2 for v, w in zip(pred, truth)) / len(truth)
    )
