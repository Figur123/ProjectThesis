"""Reading and writing values.csv. One row per photo; measuring a photo again replaces its row."""
import csv
import math
import os
import tempfile
from pathlib import Path

import config

COLUMNS = [
    "filename", "average", "peak", "background_average", "background_noise",
    "snr", "circle_x", "circle_y", "radius", "warnings",
]


def _format(value):
    """Numbers to text. Empty cell when a value is missing or not a number."""
    if value is None:
        return ""
    if isinstance(value, float):
        return "" if math.isnan(value) else f"{value:.6g}"
    return str(value)


def read_rows(csv_path=config.CSV_PATH):
    """All rows as a list of dicts (empty list if the file does not exist yet)."""
    csv_path = Path(csv_path)
    if not csv_path.exists():
        return []
    with open(csv_path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def make_row(filename, measurement, cx, cy, radius):
    return {
        "filename": filename,
        "average": _format(measurement.average),
        "peak": _format(measurement.peak),
        "background_average": _format(measurement.background_average),
        "background_noise": _format(measurement.background_noise),
        "snr": _format(measurement.snr),
        "circle_x": f"{cx:.1f}",
        "circle_y": f"{cy:.1f}",
        "radius": _format(radius),
        "warnings": " | ".join(measurement.warnings),
    }


def save_row(row, csv_path=config.CSV_PATH):
    """Add the row, or replace the existing row for the same filename.

    Written to a temporary file first and then moved into place, so a crash
    can not leave a half written values.csv.
    """
    csv_path = Path(csv_path)
    rows = read_rows(csv_path)
    replaced = False
    for i, existing in enumerate(rows):
        if existing.get("filename") == row["filename"]:
            rows[i] = row
            replaced = True
            break
    if not replaced:
        rows.append(row)

    fd, tmp_name = tempfile.mkstemp(dir=str(csv_path.parent), suffix=".tmp")
    try:
        with os.fdopen(fd, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=COLUMNS)
            writer.writeheader()
            for r in rows:
                writer.writerow({c: r.get(c, "") for c in COLUMNS})
        os.replace(tmp_name, csv_path)
    except BaseException:
        if os.path.exists(tmp_name):
            os.remove(tmp_name)
        raise
    return replaced