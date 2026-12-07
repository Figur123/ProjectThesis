"""All settings in one place. Change values here, not in the other files."""
from pathlib import Path

# Folders and files (relative to the folder this file lives in, i.e. the repo root)
REPO_ROOT = Path(__file__).resolve().parent
PHOTOS_DIR = REPO_ROOT / "photos"
CSV_PATH = REPO_ROOT / "values.csv"
DEFAULT_EXTENSION = ".png"      # added if you type a name without extension

# Measurement circle (same for every photo, so the numbers are comparable)
CIRCLE_RADIUS = 30              # pixels

# Background ring used for the noise / SNR calculation.
# The ring starts outside the circle so the beacon's glow does not leak into it.
RING_INNER_FACTOR = 1.5         # ring starts at 1.5 x circle radius
RING_OUTER_FACTOR = 2.5         # ring ends at 2.5 x circle radius
MIN_RING_PIXELS = 100           # fewer ring pixels than this -> SNR is not trusted

# Display only: contrast stretch so the beacon is easy to see.
# The measurement always uses the original pixel values.
DISPLAY_PERCENTILES = (1.0, 99.9)