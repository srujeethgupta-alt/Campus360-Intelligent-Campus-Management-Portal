"""Detect faces without launching a GUI or touching a database."""
import argparse
import sys
from pathlib import Path

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from PIL import Image, ImageOps
    from backend.vision import features
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("image", type=Path)
    args = parser.parse_args()
    with Image.open(args.image) as image:
        rgb = ImageOps.exif_transpose(image).convert("RGB")
        rgb.thumbnail((1280, 1280))
        print("Detected faces:", len(features(rgb)))
