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
    # M2, K1, O1, S2, N2, Q1, M4, MS4, MK3, M6
    design = harmonic(
        t,
        [
            28.9841042,
            15.0410686,
            13.9430356,
            30.0,
            28.4397295,
            13.3986609,
            57.9682084,
            58.9841042,
            44.0251728,
            86.9523126,
        ],
    )
    beta = np.linalg.lstsq(design[seen], obs["levels"], rcond=None)[0]
    residual = obs["levels"] - design[seen] @ beta
    edges = np.flatnonzero(~seen)
    start = obs["offset"]
    before = np.mean(residual[start - 8 : start])
    after = np.mean(residual[start : start + 8])
    return (
        design[~seen] @ beta
        + np.interp(edges, [edges[0] - 4.5, edges[-1] + 4.5], [before, after])
    ).tolist()


def fit(rows):
    """Parameter-free starter. No validation labels are used for estimation."""
    return {}
