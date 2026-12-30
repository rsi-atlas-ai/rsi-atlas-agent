def estimate(obs, model):
    # The third component of a point on the sphere is monotone in latitude.
    return obs["sites"][:, 2].argsort(kind="stable").tolist()


def fit(rows):
    """Parameter-free starter. No validation labels are used for estimation."""
    return {}
