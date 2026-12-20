#!/usr/bin/env nix-shell
#!nix-shell -i python3 -p "python3.withPackages (ps: [ ps.numpy ps.scipy ps.pillow ])"

import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

PROJECT_ROOT = Path(__file__).resolve().parent.parent
LAYOUT_DIR = PROJECT_ROOT / "assets" / "layout-views"
OUTPUT_PATH = PROJECT_ROOT / "assets" / "outputs" / "warehouse-1.png"
SCREENSHOT_COUNT = 15
DIFF_THRESHOLD = 30
MASK_DILATION = 4
ROOM_CROP_BOX = (383, 106, 1540, 1000)


def load_screenshots(directory, count):
    paths = sorted(directory.glob("Screenshot_*.png"))[:count]
    if len(paths) < count:
        sys.exit(
            f"Expected at least {count} screenshots in {directory}, found {len(paths)}"
        )
    return paths, [
        np.asarray(Image.open(p).convert("RGBA"), dtype=np.int16) for p in paths
    ]


def tooltip_mask(image, background):
    changed = np.abs(image - background).max(axis=2) > DIFF_THRESHOLD
    grown = ndimage.binary_dilation(changed, iterations=MASK_DILATION)
    labels, count = ndimage.label(grown)
    if count == 0:
        return np.zeros_like(changed)
    sizes = ndimage.sum(grown, labels, range(1, count + 1))
    largest = labels == (np.argmax(sizes) + 1)
    return ndimage.binary_fill_holes(largest)


def main():
    paths, images = load_screenshots(LAYOUT_DIR, SCREENSHOT_COUNT)
    stack = np.stack(images)
    background = np.median(stack, axis=0).astype(np.int16)
    merged = background.copy()
    for path, image in zip(paths, images):
        mask = tooltip_mask(image, background)
        merged[mask] = image[mask]
        print(f"{path.name}: overlaid {int(mask.sum())} pixels")
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(merged.astype(np.uint8), "RGBA").crop(ROOM_CROP_BOX).save(
        OUTPUT_PATH
    )
    print(f"Saved {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
