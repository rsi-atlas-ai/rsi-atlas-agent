"""Earth-relative dynamics. Distances are km and times are seconds."""

import numpy as np

DAY = 86400.0
EARTH = 398600.435507
MOON = 4902.800118
SUN = 132712440041.279419


def field(r):
    return r / (r @ r) ** 1.5


def integrate(state, days, derivative):
    # Classical RK4 on a three-hour grid. Requested days are positive integers.
    x = np.array(state, dtype=float)
    dt = DAY / 8
    results = []
    for step in range(1, days[-1] * 8 + 1):
        a = dt * derivative(x)
        b = dt * derivative(x + a / 2)
        c = dt * derivative(x + b / 2)
        d = dt * derivative(x + c)
        x += (a + 2 * b + 2 * c + d) / 6
        if step % 8 == 0 and step // 8 in days:
            results.extend(x[:6].tolist())
    return results


def relative(y):
    return np.concatenate([y[3:6], -(EARTH + MOON) * field(y[:3])])


def estimate(obs, model):
    # Approximate the missing tide as a trace-free fixed-axis tensor. This
    # identifies an axis, not its sign. Near quadrature the estimate is fragile.
    rmid = (np.array(obs["moon"][:3]) + obs["previous"][:3]) / 2
    predicted = integrate(obs["previous"], [1], relative)
    defect = (np.array(obs["moon"][3:]) - np.array(predicted[3:])) / DAY
    k = (2 * np.pi / (365.256 * DAY)) ** 2
    axis = defect + k * rmid
    axis /= max(np.linalg.norm(axis), 1e-20)

    def rhs(y):
        rate = relative(y)
        r = y[:3]
        rate[3:] += k * (3 * (axis @ r) * axis - r)
        return rate

    return integrate(obs["moon"], obs["days"], rhs)


def fit(rows):
    """Parameter-free starter. No validation labels are used for estimation."""
    return {}
