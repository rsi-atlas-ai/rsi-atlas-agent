"""Direct three-hour change from the three latest hourly increments."""
import numpy as np


def increments(rows):
    return -np.diff(rows[:, 1:5], axis=1)


def fit_shared(rows, target):
    return {"coef": np.linalg.lstsq(increments(rows), target, rcond=None)[0]}


def predict_shared(rows, state):
    return increments(rows) @ state["coef"]




def design(rows):
    height = rows[:, 1:5:1]
    slope = -np.diff(height, axis=1)
    return np.column_stack((slope, np.abs(slope), height[:, 0]))

def fit_local(rows, target):
    state = {}
    for station in np.unique(rows[:, 0]):
        key = f"s{int(station)}_"
        which = rows[:, 0] == station
        x, y = design(rows[which]), target[which]
        centre = state[key + "centre"] = x.mean(0)
        scale = state[key + "scale"] = x.std(0) + 1e-6
        x = (x - centre) / scale
        x = np.column_stack((x, np.ones(len(y))))
        penalty = 5 * np.eye(x.shape[1])
        weights = np.ones(len(y))
        for _ in range(8):
            tx = x.T * weights
            coef = np.linalg.solve(tx @ x + penalty, tx @ y)
            weights = 0.004 / np.maximum(0.004, np.abs(y - x @ coef))
        state[key + "coef"] = coef
    return state


def predict_local(rows, state):
    prediction = np.empty(len(rows))
    for station in np.unique(rows[:, 0]):
        key = f"s{int(station)}_"
        which = rows[:, 0] == station
        x = design(rows[which])
        x = (x - state[key + "centre"]) / state[key + "scale"]
        x = np.column_stack((x, np.ones(len(x))))
        prediction[which] = x @ state[key + "coef"]
    return prediction


def fit(rows, target, seed):
    state = fit_shared(rows, target)
    state.update(fit_local(rows, target))
    return state


def predict(rows, state):
    return 0.5 * predict_shared(rows, state) + 0.5 * predict_local(rows, state)
