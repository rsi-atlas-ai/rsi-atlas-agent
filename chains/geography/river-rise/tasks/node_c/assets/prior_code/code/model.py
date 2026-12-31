"""Per-gauge direct forecasts. First input column holds the gauge group."""
import numpy as np


def trend(rows):
    height = rows[:, 1:14:4]
    slope = -np.diff(height, axis=1)
    return np.column_stack((slope, np.abs(slope), height[:, 0]))

def fit_trend(rows, target):
    state = {}
    for station in np.unique(rows[:, 0]):
        key = f"s{int(station)}_"
        which = rows[:, 0] == station
        x, y = trend(rows[which]), target[which]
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


def predict_trend(rows, state):
    prediction = np.empty(len(rows))
    for station in np.unique(rows[:, 0]):
        key = f"s{int(station)}_"
        which = rows[:, 0] == station
        x = trend(rows[which])
        x = (x - state[key + "centre"]) / state[key + "scale"]
        x = np.column_stack((x, np.ones(len(x))))
        prediction[which] = x @ state[key + "coef"]
    return prediction



def design(rows):
    h = rows[:, 1::4]
    delta = -np.diff(h, axis=1)
    parts = [h[:, 0], delta[:, :3]]
    for width in (3, 6, 12, 24):
        x = h[:, :width+1]
        parts.extend([x[:, 0] - x[:, -1], x[:, 0] - x.min(1), x[:, 0] - x.max(1),
                      np.abs(delta[:, :width]).sum(1), x.min(1), x.max(1)])
    return np.column_stack(parts)


def tree(x, target, objective, rng):
    # Keep all nodes in one numeric table so replay never executes serialized objects.
    nodes = []

    def branch(which, depth):
        i = len(nodes)
        nodes.append(None)
        if len(which) >= 14 and depth < 12:
            candidates = rng.integers(0, x.shape[1], size=15)
            z = x[which[:, None], candidates]
            lo, hi = z.min(0), z.max(0)
            cut = rng.uniform(lo, hi)
            mask = z <= cut
            size = mask.sum(0)
            loss = objective[which]
            dev = (loss - loss.mean()) @ mask
            score = dev**2 / np.maximum(1, size * (len(which) - size))
            score[(size < 4) | (size > len(which) - 4)] = 0
            winner = score.argmax()
            if score[winner] > 1.e-14:
                left = mask[:, winner]
                a = branch(which[left], depth + 1)
                b = branch(which[~left], depth + 1)
                nodes[i] = (candidates[winner], cut[winner], a, b)
        if nodes[i] is None:
            nodes[i] = (-1, np.median(target[which]), i, i)
        return i

    branch(np.arange(len(x)), 0)
    return np.asarray(nodes)


def fit_event(rows, target, seed):
    state = {}
    for station in np.unique(rows[:, 0]):
        key = f"s{int(station)}_"
        which = rows[:, 0] == station
        x, y = design(rows[which]), target[which]
        rng = np.random.default_rng(seed + int(station))
        transform = np.arcsinh(y / max(0.005, np.median(np.abs(y))))
        for i in range(40):
            state[key + str(i)] = tree(x, y, transform, rng)
    return state


def predict_event(rows, state):
    prediction = np.empty(len(rows))
    for station in np.unique(rows[:, 0]):
        key = f"s{int(station)}_"
        which = rows[:, 0] == station
        x = design(rows[which])
        values = []
        for i in range(40):
            nodes = state[key + str(i)]
            pos = np.zeros(len(x), dtype=int)
            for _ in range(12):
                f, cut, left, right = nodes[pos].T
                test = x[np.arange(len(x)), f.astype(int)] <= cut
                pos = np.where(test, left, right).astype(int)
            values.append(nodes[pos, 1])
        prediction[which] = np.median(values, axis=0)
    return prediction


def fit(rows, target, seed):
    state = fit_trend(rows, target)
    state.update(fit_event(rows, target, seed))
    return state


def predict(rows, state):
    return 0.5 * predict_event(rows, state) + 0.5 * predict_trend(rows, state)
