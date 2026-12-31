"""Direct three-hour change from the three latest hourly increments."""
import numpy as np


def increments(rows):
    return -np.diff(rows[:, 1:5], axis=1)


def fit(rows, target, seed):
    return {"coef": np.linalg.lstsq(increments(rows), target, rcond=None)[0]}


def predict(rows, state):
    return increments(rows) @ state["coef"]
