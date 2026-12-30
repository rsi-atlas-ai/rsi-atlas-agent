import numpy as np


def estimate(obs, model):
    # Group into broad latitude bands, preserving arrival order within each band.
    bands = np.floor(obs["sites"][:, 2] / 850.0)
    return bands.argsort(kind="stable").tolist()


def fit(rows):
    """Parameter-free starter. No validation labels are used for estimation."""
    return {}
