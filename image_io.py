"""Finding and loading the photos. No measuring and no display code here."""
import difflib
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
from PIL import Image

import config


@dataclass
class LoadedImage:
    pixels: np.ndarray          # 2D float array, original pixel values (not rescaled)
    max_value: float            # highest possible value: 255 (8 bit) or 65535 (16 bit)
    display_pixels: np.ndarray  # original appearance for visual review
    warnings: list = field(default_factory=list)


def load_gray(path):
    """Load a PNG as a 2D array of its original grey values."""
    warnings = []
    with Image.open(path) as img:
        img.load()
        mode = img.mode

        if mode.startswith("I"):                       # 16 bit (or 32 bit int) grey
            pixels = np.asarray(img, dtype=np.float64)
            display_pixels = pixels
            max_value = 65535.0
        elif mode in ("L", "1"):                       # 8 bit grey
            pixels = np.asarray(img.convert("L"), dtype=np.float64)
            display_pixels = pixels
            max_value = 255.0
        else:                                          # RGB, RGBA, palette, grey+alpha
            display_pixels = np.asarray(img.convert("RGB"))
            rgb = display_pixels.astype(np.float64)
            max_value = 255.0
            if np.array_equal(rgb[..., 0], rgb[..., 1]) and np.array_equal(rgb[..., 1], rgb[..., 2]):
                pixels = rgb[..., 0]                   # colour file, but all channels equal = grey
            else:
                pixels = np.asarray(img.convert("L"), dtype=np.float64)
                warnings.append(
                    "The image has colour. It was converted to grey, so the values are not "
                    "the camera's raw grey values."
                )
    return LoadedImage(
        pixels=pixels,
        max_value=max_value,
        display_pixels=display_pixels,
        warnings=warnings,
    )


def resolve_photo_path(photos_dir, name):
    """Turn what the user typed into a real file inside photos_dir.

    Adds .png if no extension is given. Only files inside photos_dir are accepted.
    Raises FileNotFoundError with suggestions if nothing matches.
    """
    photos_dir = Path(photos_dir).resolve()
    name = name.strip().strip("\"'")
    if not name:
        raise ValueError("No filename given.")

    candidates = [name]
    if not Path(name).suffix:
        candidates.append(name + config.DEFAULT_EXTENSION)

    for candidate in candidates:
        path = (photos_dir / candidate).resolve()
        if photos_dir not in path.parents:             # stay inside the photos folder
            continue
        if path.is_file():
            return path

    available = []
    if photos_dir.is_dir():
        available = sorted(p.name for p in photos_dir.iterdir() if p.suffix.lower() == ".png")
    message = f"Could not find '{name}' in {photos_dir}."
    close = difflib.get_close_matches(name, available, n=3, cutoff=0.4)
    if close:
        message += " Did you mean: " + ", ".join(close) + "?"
    raise FileNotFoundError(message)