import numpy as np


def estimate(obs, model):
    width = obs["width"]
    p = obs["sites"][:, :3]

    def pack(ids):
        if len(ids) <= width:
            return ids.tolist()
        dim = np.ptp(p[ids], axis=0).argmax()
        order = ids[p[ids, dim].argsort(kind="stable")]
        cut = width * max(1, (len(ids) + width - 1) // (2 * width))
        return pack(order[:cut]) + pack(order[cut:])

    return pack(np.arange(len(p)))


def fit(rows):
    """Parameter-free starter. No validation labels are used for estimation."""
    return {}
