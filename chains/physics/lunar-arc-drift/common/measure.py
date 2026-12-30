"""Per-arc state RMSE in km-equivalent. A velocity residual is scaled by one day."""

from math import fsum, isfinite, sqrt


def loss(pred, truth):
    if type(pred) is not list or len(pred) != len(truth) or len(pred) % 6:
        raise ValueError("wrong number of components")
    if any(
        type(x) not in (int, float) or not isfinite(x) or abs(x) > 1e8 for x in pred
    ):
        raise ValueError("invalid component")
    return sqrt(
        fsum(
            ((x - y) * (86400 if i % 6 >= 3 else 1)) ** 2
            for i, (x, y) in enumerate(zip(pred, truth))
        )
        / (len(pred) // 6)
    )
