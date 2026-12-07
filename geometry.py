"""Circle and ring masks. Pure numpy, no display code."""
import numpy as np


def distance_grid(shape, cx, cy):
    """Distance from (cx, cy) to every pixel centre. Pixel (x, y) = column x, row y."""
    ys, xs = np.indices(shape)
    return np.hypot(xs - cx, ys - cy)


def circle_mask(shape, cx, cy, radius):
    """True for pixels whose centre is inside the circle."""
    return distance_grid(shape, cx, cy) <= radius


def ring_mask(shape, cx, cy, inner_radius, outer_radius):
    """True for pixels between inner_radius and outer_radius from (cx, cy)."""
    distance = distance_grid(shape, cx, cy)
    return (distance >= inner_radius) & (distance <= outer_radius)