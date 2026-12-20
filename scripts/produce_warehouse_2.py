#!/usr/bin/env nix-shell
#!nix-shell -i python3 -p "python3.withPackages (ps: [ ps.pillow ])"

from pathlib import Path

from PIL import Image

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SOURCE_PATH = PROJECT_ROOT / "assets" / "layout-views" / "Screenshot_2026-12-20_13-43-42.png"
OUTPUT_PATH = PROJECT_ROOT / "assets" / "outputs" / "warehouse-2.png"
CROP_BOX = (552, 150, 1140, 688)


def main():
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    Image.open(SOURCE_PATH).crop(CROP_BOX).save(OUTPUT_PATH)
    print(f"Saved {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
