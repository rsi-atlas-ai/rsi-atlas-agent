import numpy as np


def estimate(obs, model):
    width = obs["summary"][:, 0]
    local = obs["summary"][:, 6]
    plan = np.zeros(len(width), dtype=int)
    priority = obs["order_spread"] + 0.00001 * np.sqrt(width) * local
    plan[np.argsort(-priority, kind="stable")[: obs["trees"]]] = 1
    return plan.tolist()


def fit(rows):
    """Parameter-free starter. No validation labels are used for estimation."""
    return {}
