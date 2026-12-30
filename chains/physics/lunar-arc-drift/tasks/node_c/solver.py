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
    # Advance the illumination vector with uniform mean motion. Introduce
    # elapsed seconds as one extra state to evaluate intermediate RK stages.
    s0 = np.array(obs["sun"][:3])
    pole = np.array(obs["pole"])
    tangential = np.cross(pole, s0)
    fixed = pole * (pole @ s0)
    omega = 2 * np.pi / (365.256 * DAY)

    def rhs(y):
        angle = omega * y[6]
        s = fixed + np.cos(angle) * (s0 - fixed) + np.sin(angle) * tangential
        rate = relative(y[:6])
        rate[3:] += SUN * (field(s - y[:3]) - field(s))
        return np.append(rate, 1.0)

    return integrate(obs["moon"] + [0.0], obs["days"], rhs)


def fit(rows):
    """Parameter-free starter. No validation labels are used for estimation."""
    return {}
