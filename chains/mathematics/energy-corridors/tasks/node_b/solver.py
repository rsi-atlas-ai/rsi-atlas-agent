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
    avg = obs["load"].mean(axis=0)
    low, high = avg.min(), avg.max()
    for _ in range(55):
        mid = (low + high) / 2
        q = np.clip((mid - avg) / (1 + obs["wear"]), -obs["rate"], obs["rate"])
        if q.sum() > 0:
            high = mid
        else:
            low = mid
    return scale_to_fit(q, obs)


def fit(rows):
    """Parameter-free starter. No validation labels are used for estimation."""
    return {}
