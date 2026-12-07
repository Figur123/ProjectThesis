# Beacon Photo Analysis

Python tools to locate a beacon in photos, measure its brightness and background, and compare results across distances.

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Measure photos

Photos belong in `photos/`. Run one photo, or process all PNGs:

```bash
python main.py 1_1.png
python main.py --all
```

With no filename, the program prompts you to choose one. Review the detected red circle in the photo window: click to reposition it, press **Enter** to measure, or **Esc** to skip. Measurements are saved to `values.csv`.

## Create plots

```bash
python plot.py
```

Plots are saved in `plots/`. Each numeric measurement gets its own figure, with `_1` in blue and `_2` in orange. Numeric filename prefixes give the distance; `koop` maps to 8 and `GG` to 9. SNR is plotted in dB, and average minus background average uses a logarithmic Y-axis.
