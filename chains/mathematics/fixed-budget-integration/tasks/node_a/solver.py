"""Fixed observation design used by every solver. No function-evaluation API."""

from math import fsum
from random import Random

DIMENSION = 64
BUDGET = 4096


def columns(key):
    """Regenerate the transposed point matrix in column-major draw order."""
    rng = Random(key)
    return [[2.0 * rng.random() - 1.0 for _ in range(BUDGET)] for _ in range(DIMENSION)]


def estimate(obs, model):
    return compute(columns(obs["design_key"]), obs["values"].tolist(), obs["known"])


def compute(columns, values, known):
    return fsum(values) / len(values)


def fit(rows):
    """Parameter-free starter. No validation labels are used for estimation."""
    return {}
