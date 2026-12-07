"""Automatic suggestion of where the beacon is. No display code here.

Idea: the best place for the circle is where the circle average is highest.
That is found by averaging the image with a disk the size of the circle and
taking the maximum. A few centroid steps then centre the circle on the hot spot.
"""
import numpy as np
from scipy.signal import fftconvolve

import config
from geometry import circle_mask


def _disk_kernel(radius):
    """Disk of ones, normalised so that convolving gives the average inside the disk."""
    r = int(np.ceil(radius))
    ys, xs = np.mgrid[-r:r + 1, -r:r + 1]
    kernel = (np.hypot(xs, ys) <= radius).astype(np.float64)
    return kernel / kernel.sum()


def find_beacon(pixels, radius=config.CIRCLE_RADIUS, refine_steps=3):
    """Return (x, y) of the suggested circle centre.

    Centres closer than `radius` to the image border are skipped, so the
    circle is fully inside the image (unless the image is too small for that).
    """
    height, width = pixels.shape
    disk_average = fftconvolve(pixels, _disk_kernel(radius), mode="same")

    r = int(np.ceil(radius))
    if height > 2 * r and width > 2 * r:
        allowed = np.full(pixels.shape, -np.inf)
        allowed[r:height - r, r:width - r] = disk_average[r:height - r, r:width - r]
        disk_average = allowed

    y, x = np.unravel_index(np.argmax(disk_average), disk_average.shape)
    return _refine_centroid(pixels, float(x), float(y), radius, refine_steps)


def _refine_centroid(pixels, cx, cy, radius, steps):
    """Move the centre towards the brightness-weighted centre of the pixels in the circle."""
    background = np.median(pixels)
    ys, xs = np.indices(pixels.shape)
    for _ in range(steps):
        inside = circle_mask(pixels.shape, cx, cy, radius)
        weights = np.clip(pixels - background, 0, None) * inside
        total = weights.sum()
        if total <= 0:
            break
        cx = float((weights * xs).sum() / total)
        cy = float((weights * ys).sum() / total)
    return cx, cy