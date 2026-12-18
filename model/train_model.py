"""Prepare and verify reference embeddings for the pre-trained SFace model."""
import argparse
import sys
from pathlib import Path

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from model.predict_face import DEFAULT_FOLDER, references
    import numpy as np
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--photos", type=Path, default=DEFAULT_FOLDER)
    parser.add_argument("--output", type=Path, help="Optional new .npz file. Contains sensitive face data.")
    args = parser.parse_args()
    samples = references(args.photos)
    print("Enrolled reference faces:", len(samples))
    if args.output:
        with args.output.open("xb") as f:
            np.savez_compressed(f, rolls=[s["roll_no"] for s in samples],
                                embeddings=[s["embedding"] for s in samples])
