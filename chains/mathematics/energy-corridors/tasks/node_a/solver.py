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
    action = np.zeros(24)
    step = np.clip(
        (avg[1::2] - avg[::2]) / (2 * (1 + obs["wear"])), -obs["rate"], obs["rate"]
    )
    action[::2] = step
    action[1::2] = -step
    return scale_to_fit(action, obs)


def fit(rows):
    """Parameter-free starter. No validation labels are used for estimation."""
    return {}
