"""Match a local image against a folder of reference portraits."""
import argparse
import sys
from pathlib import Path

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from model.predict_face import references, predict, DEFAULT_FOLDER
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("image", type=Path)
    parser.add_argument("--photos", type=Path, default=DEFAULT_FOLDER)
    args = parser.parse_args()
    print(predict(args.image.read_bytes(), references(args.photos)))
