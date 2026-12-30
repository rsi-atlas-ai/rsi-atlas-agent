"""One-hour lossless storage convention. Positive transfers charge the battery."""

import numpy as np


def scale_to_fit(p, obs):
    q = np.asarray(p, dtype=float)
    q = q - q.mean()
    excess = max(
        1.0,
        np.max(np.abs(q)) / obs["rate"],
        2 * np.max(np.abs(q.cumsum())) / obs["energy"],
    )
    return (q / excess).tolist()


def estimate(obs, model):
    from scipy.optimize import minimize

    avg = obs["load"].mean(axis=0)

    def cost(q):
        return 2 * avg @ q + (1 + obs["wear"]) * (q @ q)

    def grad(q):
        return 2 * (avg + (1 + obs["wear"]) * q)

    trace = np.tril(np.ones((23, 24)))
    res = minimize(
        cost,
        np.zeros(24),
        jac=grad,
        method="SLSQP",
        bounds=[(-obs["rate"], obs["rate"])] * 24,
        constraints=[
            {"type": "eq", "fun": lambda q: q.sum(), "jac": lambda q: np.ones(24)},
            {
                "type": "ineq",
                "fun": lambda q: obs["energy"] / 2 - trace @ q,
                "jac": lambda q: -trace,
            },
            {
                "type": "ineq",
                "fun": lambda q: obs["energy"] / 2 + trace @ q,
                "jac": lambda q: trace,
            },
        ],
        options={"ftol": 1.0e-10, "maxiter": 180},
    )
    if not res.success:
        raise RuntimeError("Storage QP did not converge")
    return scale_to_fit(res.x, obs)


def fit(rows):
    """Parameter-free starter. No validation labels are used for estimation."""
    return {}
