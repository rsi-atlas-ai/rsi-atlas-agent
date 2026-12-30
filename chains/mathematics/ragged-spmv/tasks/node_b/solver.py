import numpy as np


def estimate(obs, model):
    rows = np.argsort(-np.diff(obs["indptr"]), kind="stable")
    return [rows.tolist(), list(range(obs["cols"]))]


def fit(rows):
    """Parameter-free starter. No validation labels are used for estimation."""
    return {}
