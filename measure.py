"""The measurement maths. No display code, no file code: easy to check by hand.

SNR definition used (a contrast-to-noise ratio):

    SNR = (mean inside circle - mean in background ring) / std of background ring
"""
from dataclasses import dataclass, field
from typing import Optional

import numpy as np

import config
from geometry import circle_mask, ring_mask


@dataclass
class Measurement:
    average: float                       # mean pixel value inside the circle
    peak: float                          # highest pixel value inside the circle
    background_average: float            # mean pixel value in the ring (nan if no ring pixels)
    background_noise: float              # standard deviation of the ring pixels (nan if none)
    snr: Optional[float]                 # None when it can not be calculated
    circle_pixels: int
    ring_pixels: int
    warnings: list = field(default_factory=list)


def measure(pixels, cx, cy, radius=config.CIRCLE_RADIUS, max_value=255.0,
            ring_inner_factor=config.RING_INNER_FACTOR,
            ring_outer_factor=config.RING_OUTER_FACTOR,
            min_ring_pixels=config.MIN_RING_PIXELS):
    """Measure the beacon at (cx, cy). Pixel (x, y) = column x, row y."""
    warnings = []

    inside = circle_mask(pixels.shape, cx, cy, radius)
    circle_values = pixels[inside]
    if circle_values.size == 0:
        raise ValueError("The circle contains no pixels. Is the position inside the image?")

    # A circle that sticks out of the image is measured with the pixels that are inside it.
    height, width = pixels.shape
    if cx - radius < 0 or cy - radius < 0 or cx + radius > width - 1 or cy + radius > height - 1:
        warnings.append("The circle sticks out of the image. Only the pixels inside the image were used.")

    average = float(circle_values.mean())
    peak = float(circle_values.max())

    if peak >= max_value:
        warnings.append(
            f"Saturated: the peak is at the maximum value ({max_value:.0f}). "
            "The real beacon signal may be higher than measured."
        )

    ring = ring_mask(pixels.shape, cx, cy, radius * ring_inner_factor, radius * ring_outer_factor)
    ring_values = pixels[ring]

    if ring_values.size == 0:
        warnings.append("No background ring pixels inside the image. Background and SNR not calculated.")
        return Measurement(average, peak, float("nan"), float("nan"), None,
                           int(circle_values.size), 0, warnings)

    background_average = float(ring_values.mean())
    background_noise = float(ring_values.std())            # population std (ddof=0)

    if ring_values.size < min_ring_pixels:
        warnings.append(
            f"Only {ring_values.size} background pixels (less than {min_ring_pixels}). "
            "Background and SNR are not reliable."
        )

    if background_noise > 0:
        snr = (average - background_average) / background_noise
    else:
        snr = None
        warnings.append("The background has no variation, so the SNR is not defined.")

    return Measurement(average, peak, background_average, background_noise, snr,
                       int(circle_values.size), int(ring_values.size), warnings)