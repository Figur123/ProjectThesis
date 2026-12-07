"""Plot each numeric measurement in values.csv against the distance index."""
import csv
import math
from pathlib import Path

import matplotlib.pyplot as plt

import config

SERIES_COLORS = {"1": "tab:blue", "2": "tab:orange"}
SPECIAL_DISTANCES = {"koop": 8.0, "gg": 9.0}


def _distance_and_series(filename: str) -> tuple[float, str] | None:
    stem = Path(filename).stem
    prefix, separator, series = stem.rpartition("_")
    if not separator or series not in SERIES_COLORS:
        return None

    try:
        distance = float(prefix)
    except ValueError:
        distance = SPECIAL_DISTANCES.get(prefix.casefold(), math.nan)

    if not math.isfinite(distance):
        return None
    return distance, series


def make_plots(
    csv_path: Path = config.CSV_PATH,
    output_dir: Path = config.REPO_ROOT / "plots",
) -> list[Path]:
    """Save one figure per numeric CSV attribute and return the saved paths."""
    with open(csv_path, newline="", encoding="utf-8") as csv_file:
        reader = csv.DictReader(csv_file)
        if not reader.fieldnames:
            raise ValueError(f"No CSV columns found in {csv_path}.")
        rows = list(reader)

    if not rows:
        raise ValueError(f"No measurement rows found in {csv_path}.")

    numeric_columns = [
        column
        for column in reader.fieldnames
        if column not in {"filename", "warnings"}
    ]
    difference_column = "average_minus_background_average"
    plot_columns = numeric_columns.copy()
    if "average" in numeric_columns and "background_average" in numeric_columns:
        plot_columns.append(difference_column)

    points = {"1": {}, "2": {}}
    for row in rows:
        position = _distance_and_series(row.get("filename", ""))
        if position is None:
            continue
        distance, series = position
        for column in numeric_columns:
            try:
                value = float(row.get(column, ""))
            except (TypeError, ValueError):
                continue
            if math.isfinite(value):
                if column == "snr":
                    if value <= 0:
                        continue
                    value = 20 * math.log10(value)
                points[series].setdefault(column, []).append((distance, value))
        if difference_column in plot_columns:
            try:
                difference = float(row["average"]) - float(row["background_average"])
            except (KeyError, TypeError, ValueError):
                continue
            if math.isfinite(difference):
                points[series].setdefault(difference_column, []).append((distance, difference))

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    saved_paths = []
    for column in plot_columns:
        figure, axes = plt.subplots()
        has_values = False
        for series, label in (("1", "X_1"), ("2", "X_2")):
            observations = sorted(points[series].get(column, []))
            if observations:
                distances, values = zip(*observations)
                axes.plot(
                    distances,
                    values,
                    marker="o",
                    color=SERIES_COLORS[series],
                    label=label,
                )
                has_values = True

        if not has_values:
            plt.close(figure)
            continue

        title = "SNR (dB)" if column == "snr" else column.replace("_", " ").title()
        axes.set_title(f"{title} by distance")
        axes.set_xlabel("Distance X")
        axes.set_ylabel(title)
        if column == difference_column:
            axes.set_yscale("log")
        axes.grid(True, alpha=0.3)
        axes.legend()
        figure.tight_layout()
        output_path = output_dir / f"{column}.png"
        figure.savefig(output_path, dpi=150)
        plt.close(figure)
        saved_paths.append(output_path)

    if not saved_paths:
        raise ValueError("No numeric measurements matched the expected filename pattern.")
    return saved_paths


if __name__ == "__main__":
    for path in make_plots():
        print(f"Saved {path}")
