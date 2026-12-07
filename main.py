"""Command-line entry point for measuring beacon photos."""
import argparse
import sys
from pathlib import Path

import config
import numpy as np
from detect import find_beacon
from image_io import load_gray, resolve_photo_path
from measure import measure
from storage import make_row, save_row


def review_placement(
    pixels,
    cx: float,
    cy: float,
    radius: float,
    photo_name: str,
) -> tuple[float, float] | None:
    """Show the detected circle and let the user accept or reposition it."""
    import matplotlib
    import matplotlib.pyplot as plt
    from matplotlib.patches import Circle

    backend = matplotlib.get_backend().lower()
    noninteractive_backends = {"agg", "cairo", "pdf", "pgf", "ps", "svg", "template"}
    if backend in noninteractive_backends or "inline" in backend:
        raise RuntimeError(
            "The photo review needs a graphical Matplotlib backend. "
            "Run this from a desktop session with a GUI backend enabled."
        )

    figure, axes = plt.subplots()
    if pixels.ndim == 2:
        low, high = np.percentile(pixels, config.DISPLAY_PERCENTILES)
        if low >= high:
            high = low + 1
        axes.imshow(pixels, cmap="gray", vmin=low, vmax=high, origin="upper")
    else:
        axes.imshow(pixels, origin="upper")
    circle = Circle((cx, cy), radius, fill=False, color="red", linewidth=1.5)
    axes.add_patch(circle)
    axes.set_title(
        f"{photo_name}: click to move the red circle; "
        "press Enter to measure or Esc to cancel"
    )
    axes.set_xlabel("Click the image to adjust the center")

    selection = {"center": (cx, cy), "confirmed": False}

    def on_click(event):
        if event.inaxes is axes and event.xdata is not None and event.ydata is not None:
            selection["center"] = (float(event.xdata), float(event.ydata))
            circle.center = selection["center"]
            figure.canvas.draw_idle()

    def on_key(event):
        if event.key in ("enter", "return"):
            selection["confirmed"] = True
            plt.close(figure)
        elif event.key in ("escape", "esc"):
            plt.close(figure)

    figure.canvas.mpl_connect("button_press_event", on_click)
    figure.canvas.mpl_connect("key_press_event", on_key)
    plt.show(block=True)

    if not selection["confirmed"]:
        return None
    return selection["center"]


def process_photo(name: str) -> None:
    """Detect, review, and measure a photo, then add or update its CSV row."""
    path = resolve_photo_path(config.PHOTOS_DIR, name)
    image = load_gray(path)
    cx, cy = find_beacon(image.pixels)
    placement = review_placement(
        image.display_pixels,
        cx,
        cy,
        config.CIRCLE_RADIUS,
        path.name,
    )
    if placement is None:
        print(f"Skipped {path.name}; placement was not confirmed.")
        return
    cx, cy = placement

    result = measure(
        image.pixels,
        cx,
        cy,
        max_value=image.max_value,
    )
    result.warnings[:0] = image.warnings

    replaced = save_row(
        make_row(path.name, result, cx, cy, config.CIRCLE_RADIUS)
    )
    print(f"{path.name}: centre=({cx:.1f}, {cy:.1f})")
    print(
        f"  Average: {result.average:.6g}  Peak: {result.peak:.6g}  "
        f"Background: {result.background_average:.6g}"
    )
    print(f"  SNR: {result.snr:.6g}" if result.snr is not None else "  SNR: not available")
    for warning in result.warnings:
        print(f"  Warning: {warning}")
    action = "Updated" if replaced else "Saved"
    print(f"  {action} results in {config.CSV_PATH}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Automatically detect and measure the beacon in a photo."
    )
    parser.add_argument(
        "photo",
        nargs="?",
        help="photo filename in the photos folder (the .png extension is optional)",
    )
    parser.add_argument(
        "--all",
        action="store_true",
        help="measure every PNG in the photos folder",
    )
    args = parser.parse_args(argv)

    if args.all and args.photo:
        parser.error("provide a photo filename or --all, not both")

    if args.all:
        photos = sorted(config.PHOTOS_DIR.glob("*.png"))
        if not photos:
            print(f"No PNG photos found in {config.PHOTOS_DIR}.", file=sys.stderr)
            return 1
        names = [photo.name for photo in photos]
    else:
        name = args.photo
        if name is None:
            name = input("Photo filename in photos/: ")
        names = [name]

    try:
        for name in names:
            process_photo(name)
    except (OSError, RuntimeError, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())