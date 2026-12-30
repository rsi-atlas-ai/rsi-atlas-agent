"""Reconstruct missing hours from complete samples outside one contiguous outage."""

import numpy as np


def time_grid(x):
    t = np.arange(x["hours"], dtype=float)
    available = (t < x["offset"]) | (t >= x["offset"] + x["width"])
    if available.sum() != len(x["levels"]):
        raise ValueError("unexpected series length")
    return t, available


def harmonic(t, speed):
    phi = np.deg2rad(t[:, None] * np.asarray(speed))
    return np.column_stack((np.ones(len(t)), np.cos(phi), np.sin(phi)))


def estimate(obs, model):
    t, seen = time_grid(obs)
    # M2 and K1 give a first approximation to mixed tides.
    design = harmonic(t, [28.9841042, 15.0410686])
    beta = np.linalg.lstsq(design[seen], obs["levels"], rcond=None)[0]
    return (design[~seen] @ beta).tolist()


def fit(rows):
    """Parameter-free starter. No validation labels are used for estimation."""
    return {}
