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
    from scipy.sparse.linalg import LinearOperator, cg

    image, keep = unpack(obs)
    h = spectrum(image.shape, obs["sigma"])

    def blur(u):
        return np.fft.ifft2(h * np.fft.fft2(u)).real

    f = 4 * np.sin(np.pi * np.fft.fftfreq(len(image))) ** 2
    weight = (obs["noise"] / 0.085) ** 2

    def normal(v):
        u = v.reshape(image.shape)
        smooth = np.fft.ifft2((f[None, :] + f[:, None]) * np.fft.fft2(u)).real
        return (blur(keep * blur(u)) + weight * smooth).ravel()

    op = LinearOperator((image.size, image.size), matvec=normal, dtype=np.float64)
    x, info = cg(op, blur(image * keep).ravel(), maxiter=80, rtol=1.0e-7)
    if info < 0:
        raise ArithmeticError("Invalid normal equations")
    return flatten(x)


def fit(rows):
    """Parameter-free starter. No validation labels are used for estimation."""
    return {}
