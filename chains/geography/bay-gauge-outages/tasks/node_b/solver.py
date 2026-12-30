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
    # M2, K1, O1 and S2
    design = harmonic(t, [28.9841042, 15.0410686, 13.9430356, 30.0])
    beta = np.linalg.lstsq(design[seen], obs["levels"], rcond=None)[0]
    residual = obs["levels"] - design[seen] @ beta
    # Average one lunar day at each edge to suppress residual tidal cycles.
    h = obs["offset"]
    edge = np.flatnonzero(~seen)
    anchors = [np.mean(residual[h - 25 : h]), np.mean(residual[h : h + 25])]
    bridge = np.interp(edge, [edge[0] - 13, edge[-1] + 13], anchors)
    return (design[~seen] @ beta + bridge).tolist()


def fit(rows):
    """Parameter-free starter. No validation labels are used for estimation."""
    return {}
