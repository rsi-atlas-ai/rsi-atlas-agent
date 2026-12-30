import numpy as np


def estimate(obs, model):
    plan = np.zeros(len(obs["fee"]), dtype=int)
    plan[np.argsort(-obs["summary"][:, 0], kind="stable")[: obs["trees"]]] = 1
    return plan.tolist()


def fit(rows):
    """Parameter-free starter. No validation labels are used for estimation."""
    return {}
