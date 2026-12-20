#!/usr/bin/env nix-shell
#!nix-shell -i python3 -p "python3.withPackages (ps: [ ps.pillow ])"

import re
import sys
from pathlib import Path

from PIL import Image

PROJECT_ROOT = Path(__file__).resolve().parent.parent
README_PATH = PROJECT_ROOT / "README.md"
ITEMS_DIR = PROJECT_ROOT / "assets" / "items-views"
OUTPUT_DIR = PROJECT_ROOT / "assets" / "outputs"
CHEST_BOX = (464, 252, 1406, 604)
WARDROBE_BOX = (356, 243, 1482, 666)
WARDROBE_CATEGORIES = {"Wearables & Rings"}
PINNED_SCREENSHOTS = {"Tackles & Baits": "Screenshot_2026-12-20_14-25-02.png"}


def read_categories(readme_path):
    lines = readme_path.read_text().splitlines()
    return [line[4:].strip() for line in lines if line.startswith("### ")]


def slugify(category):
    words = category.lower().replace("&", "and")
    return re.sub(r"[^a-z0-9]+", "-", words).strip("-")


def main():
    categories = read_categories(README_PATH)
    pinned_names = set(PINNED_SCREENSHOTS.values())
    unpinned_categories = [c for c in categories if c not in PINNED_SCREENSHOTS]
    unpinned_screenshots = [p for p in sorted(ITEMS_DIR.glob("Screenshot_*.png")) if p.name not in pinned_names]
    if len(unpinned_categories) != len(unpinned_screenshots):
        sys.exit(f"{len(unpinned_categories)} categories but {len(unpinned_screenshots)} screenshots")
    screenshot_of = dict(zip(unpinned_categories, unpinned_screenshots))
    screenshot_of.update({c: ITEMS_DIR / name for c, name in PINNED_SCREENSHOTS.items()})
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    for category in categories:
        screenshot = screenshot_of[category]
        box = WARDROBE_BOX if category in WARDROBE_CATEGORIES else CHEST_BOX
        output_path = OUTPUT_DIR / f"item-{slugify(category)}.png"
        Image.open(screenshot).crop(box).save(output_path)
        print(f"{screenshot.name} -> {output_path.name}")


if __name__ == "__main__":
    main()
