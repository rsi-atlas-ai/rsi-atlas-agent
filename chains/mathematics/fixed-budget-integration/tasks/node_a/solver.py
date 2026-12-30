"""Starter A. The target is an expectation under the uniform probability law."""

from math import fsum


def estimate(columns, values, known):
    return fsum(values) / len(values)
