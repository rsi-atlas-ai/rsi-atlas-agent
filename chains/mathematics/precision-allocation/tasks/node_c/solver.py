import numpy as np


def estimate(obs, model):
    # Favor large local values where absolute rounding errors can be costly.
    priority = obs["summary"][:, 6]
    order = np.argsort(-priority, kind="stable")
    answer = [1] * len(order)
    budget = obs["budget"]
    for ix in order:
        if obs["fee"][ix] <= budget:
            answer[ix] = 2
            budget -= int(obs["fee"][ix])
    return answer


def fit(rows):
    """Parameter-free starter. No validation labels are used for estimation."""
    return {}
