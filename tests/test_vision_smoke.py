"""Exercise the shipped CPU models without reading any personal data."""
import hashlib
import unittest

import numpy as np
from PIL import Image

from backend import vision
from backend.fetch_models import MODELS, PAD_DIGEST, PAD_PATH, ROOT


class VisionSmokeTests(unittest.TestCase):
    def test_packaged_models_and_blank_frame(self):
        for name, digest in MODELS.items():
            weights = (ROOT / (name + ".onnx")).read_bytes()
            self.assertEqual(hashlib.sha256(weights).hexdigest(), digest)
        self.assertEqual(hashlib.sha384(PAD_PATH.read_bytes()).hexdigest(), PAD_DIGEST)
        self.assertEqual(vision.features(Image.new("RGB", (320, 240), "gray")), [])
        blank = np.zeros((128, 128, 3), dtype=np.uint8)
        vector = vision._recognizer.feature(blank)
        self.assertEqual(vector.shape, (1, 128))
        self.assertTrue(np.isfinite(vector).all())
        self.assertTrue(np.isfinite(vision._live_score(blank, (0, 0, 128, 128))))
