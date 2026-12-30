"""Discrete periodic point-spread functions on 64 by 64 patches."""

import numpy as np
from scipy.ndimage import gaussian_filter


def spectrum(shape, sigma):
    impulse = np.zeros(shape)
    impulse[0, 0] = 1.0
    return np.fft.fft2(gaussian_filter(impulse, sigma, mode="wrap", truncate=4.0)).real


def unpack(obs):
    image = obs["observed"]
    keep = obs["valid"]
    if image.shape != (64, 64) or keep.shape != image.shape:
        raise ValueError("Bad patch grid")
    return image, keep


def flatten(x):
    return np.clip(x, 0.0, 1.0).ravel().tolist()


def estimate(obs, model):
    image, _ = unpack(obs)
    h = spectrum(image.shape, obs["sigma"])
    # Constant signal-to-noise assumption, normalized to preserve the DC term.
    return flatten(np.fft.ifft2(np.fft.fft2(image) * h * 1.004 / (h * h + 0.004)).real)


def fit(rows):
    """Parameter-free starter. No validation labels are used for estimation."""
    return {}
