"""Fixed observation design used by every solver. No function-evaluation API."""

from math import fsum
from operator import mul
from random import Random

DIMENSION = 64
BUDGET = 4096


def columns(key):
    """Regenerate the transposed point matrix in column-major draw order."""
    rng = Random(key)
    return [[2.0 * rng.random() - 1.0 for _ in range(BUDGET)] for _ in range(DIMENSION)]


def estimate(obs, model):
    return compute(columns(obs["design_key"]), obs["values"].tolist(), obs["known"])


def compute(columns, values, known):
    half = len(values) // 2
    folds = [slice(0, half), slice(half, None)]

    def correct(fit, apply):
        y = values[fit]
        mean = fsum(y) / half
        centered = [v - mean for v in y]
        adjustment = 0.0
        # A supplied shortlist can focus the fit. Otherwise use all columns.
        for j in known or range(len(columns)):
            x = columns[j]
            beta = 3.0 * fsum(map(mul, centered, x[fit])) / half
            adjustment += beta * fsum(x[apply]) / half
        return fsum(values[apply]) / half - adjustment

    return (correct(*folds) + correct(*reversed(folds))) / 2.0


def fit(rows):
    """Parameter-free starter. No validation labels are used for estimation."""
    return {}
