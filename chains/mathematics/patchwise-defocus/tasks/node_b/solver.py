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
    image, keep = unpack(obs)
    h = spectrum(image.shape, obs["sigma"])
    # Interpolate across detector defects when present.
    filled = image.copy()
    idx = np.arange(image.shape[1])
    for y, row in enumerate(image):
        ok = keep[y]
        if not ok.all():
            filled[y] = np.interp(idx, idx[ok], row[ok], period=len(idx))
    f = np.fft.fftfreq(len(image))
    diff = 4 * np.sin(np.pi * f) ** 2
    reg = (obs["noise"] / 0.085) ** 2
    filt = h / (h * h + reg * (diff[:, None] + diff[None, :]))
    return flatten(np.fft.ifft2(np.fft.fft2(filled) * filt).real)


def fit(rows):
    """Parameter-free starter. No validation labels are used for estimation."""
    return {}
