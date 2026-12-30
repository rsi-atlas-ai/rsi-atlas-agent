"""Starter B. Cross-fit centered linear controls with unit-population moments."""

from math import fsum
from operator import mul


def estimate(columns, values, known):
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
