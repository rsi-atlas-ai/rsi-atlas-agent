"""Starter C. Select univariate linear and quadratic controls within each fold."""

from math import fsum, sqrt
from operator import mul


def estimate(columns, values, known):
    half = len(values) // 2
    folds = [slice(0, half), slice(half, None)]

    def correct(fit, apply):
        mean = fsum(values[fit]) / half
        y = [v - mean for v in values[fit]]
        candidates = []
        for j in known or range(len(columns)):
            x = columns[j]
            q = [v * v - 1.0 / 3 for v in x]
            for feature, inv_var in [(x, 3.0), (q, 45.0 / 4)]:
                cov = fsum(map(mul, feature[fit], y)) / half
                candidates.append(
                    (
                        abs(cov) * sqrt(inv_var),
                        cov * inv_var,
                        fsum(feature[apply]) / half,
                    )
                )
        selected = sorted(candidates, reverse=True)[:12]
        adjustment = fsum(beta * avg for _, beta, avg in selected)
        return fsum(values[apply]) / half - adjustment

    return (correct(*folds) + correct(*reversed(folds))) / 2.0
