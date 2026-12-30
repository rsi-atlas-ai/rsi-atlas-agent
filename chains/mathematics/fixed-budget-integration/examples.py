"""Generate labeled public examples. Never use these keys as hidden data."""

from math import sin
from random import Random


def public_example(node, index, columns):
    rng = Random("integration-public-v1/" + node + "/" + str(index))
    key = rng.getrandbits(52)
    x = columns(key)
    active = rng.sample(range(len(x)), 5)
    b = rng.uniform(-3, 3)
    y = [b] * len(x[0])
    for j, col in enumerate(x):
        weight = rng.uniform(-0.02, 0.02)
        for i, t in enumerate(col):
            y[i] += weight * sin(2 * t)
    for j in active:
        lin = rng.choice([-1, 1]) * rng.uniform(0.45, 0.95)
        quad = rng.choice([-1, 1]) * (0.2 if node == "a" else rng.uniform(1, 2))
        for i, t in enumerate(x[j]):
            y[i] += lin * t + quad * (t * t - 1 / 3)
    if node == "c":
        # Public practice example only. A 3D peak with an analytic integral.
        a, c, d = (x[j] for j in active[:3])
        for i in range(len(y)):
            y[i] += 18 * ((1 + a[i]) * (1 - c[i]) * (1 + d[i]) / 8) ** 3
        b += 18 / 64
    return {
        "seed": [11, 29][index % 2],
        "sample_id": "public-" + str(index),
        "design_key": key,
        "values": y,
        "known": sorted(active) if node == "a" else [],
        "integral": b,
    }
