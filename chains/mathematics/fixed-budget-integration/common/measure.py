"""Squared error of one estimated kernel expectation."""

from math import isfinite


def loss(pred, truth):
    if type(pred) not in (int, float) or not isfinite(pred) or abs(pred) > 1e8:
        raise ValueError("invalid scalar estimate")
    return (float(pred) - float(truth)) ** 2
