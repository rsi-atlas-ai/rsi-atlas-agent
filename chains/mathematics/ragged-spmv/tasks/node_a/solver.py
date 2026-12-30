def estimate(obs, model):
    return [list(range(len(obs["indptr"]) - 1)), list(range(obs["cols"]))]


def fit(rows):
    """Parameter-free starter. No validation labels are used for estimation."""
    return {}
