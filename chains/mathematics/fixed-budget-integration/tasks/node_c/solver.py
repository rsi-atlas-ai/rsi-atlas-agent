"""Fixed observation design used by every solver. No function-evaluation API."""

from random import Random

DIMENSION = 64
BUDGET = 4096


def columns(key):
    """Regenerate the transposed point matrix in column-major draw order."""
    rng = Random(key)
    return [[2.0 * rng.random() - 1.0 for _ in range(BUDGET)] for _ in range(DIMENSION)]


def estimate(obs, model):
    from itertools import combinations

    import numpy as np

    y = obs["values"]
    x = np.array(columns(obs["design_key"])).T
    # Rank by four marginal Legendre projections, then add low-order interactions.
    basis = [
        x,
        (3 * x * x - 1) / 2,
        (5 * x**3 - 3 * x) / 2,
        (35 * x**4 - 30 * x * x + 3) / 8,
    ]
    estimates = []
    for fit, apply in [
        (slice(0, 2048), slice(2048, None)),
        (slice(2048, None), slice(0, 2048)),
    ]:
        target = y[fit] - np.mean(y[fit])
        score = sum((2 * j + 3) * (target @ q[fit]) ** 2 for j, q in enumerate(basis))
        active = np.argsort(score)[-5:]
        terms = [q[:, active] for q in basis]
        for j, k in combinations(active, 2):
            terms.append((x[:, j] * x[:, k])[:, None])
            terms.append((basis[1][:, j] * x[:, k])[:, None])
            terms.append((basis[1][:, k] * x[:, j])[:, None])
            terms.append((basis[1][:, j] * basis[1][:, k])[:, None])
        Z = np.column_stack(terms)
        F = Z[fit] - np.mean(Z[fit], axis=0)
        beta = np.linalg.solve(F.T @ F + np.eye(Z.shape[1]) * 0.05, F.T @ target)
        estimates.append(float(np.mean(y[apply] - Z[apply] @ beta)))
    return sum(estimates) / 2.0


def fit(rows):
    """Parameter-free starter. No validation labels are used for estimation."""
    return {}
