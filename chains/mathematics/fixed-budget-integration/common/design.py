"""Fixed observation design used by every solver. No function-evaluation API."""

from random import Random

DIMENSION = 64
BUDGET = 4096


def columns(key):
    """Regenerate the transposed point matrix in column-major draw order."""
    rng = Random(key)
    return [[2.0 * rng.random() - 1.0 for _ in range(BUDGET)] for _ in range(DIMENSION)]


def solve_row(estimate, row):
    values = row["values"]
    if len(values) != BUDGET:
        raise ValueError("Wrong number of observations")
    return estimate(columns(row["design_key"]), values, row["known"])
