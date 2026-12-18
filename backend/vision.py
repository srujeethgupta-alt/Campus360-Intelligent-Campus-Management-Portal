"""Local YuNet detection and SFace matching. Scan images never go to disk."""
import base64
from io import BytesIO
from hashlib import sha384
from threading import Lock

from PIL import Image, ImageOps
from .fetch_models import ROOT, MODELS, PAD_DIGEST, PAD_PATH

_lock = Lock()
_detector = _recognizer = _pad = None


def decode(encoded):
    try:
        if not isinstance(encoded, str):
            raise ValueError()
        raw = base64.b64decode(encoded.split(",", 1)[-1], validate=True)
        with Image.open(BytesIO(raw), formats=["JPEG", "PNG", "WEBP"]) as image:
            if image.width * image.height > 16_000_000 or min(image.size) < 32:
                raise ValueError()
            image = ImageOps.exif_transpose(image).convert("RGB")
            image.thumbnail((1280, 1280))
            return image
    except (ValueError, OSError, SyntaxError, Image.DecompressionBombError) as exc:
        raise ValueError("Choose a valid JPEG, PNG or WebP image up to 16 megapixels.") from exc


def _live_score(frame, face):
    """Open Model Zoo anti-spoof-mn3, original 128px RGB input, class 0 is live."""
    import cv2
    import numpy as np
    global _pad
    if _pad is None:
        if not PAD_PATH.is_file() or sha384(PAD_PATH.read_bytes()).hexdigest() != PAD_DIGEST:
            raise ValueError("Liveness model unavailable. Run python backend/fetch_models.py.")
        _pad = cv2.dnn.readNetFromONNX(str(PAD_PATH))
    x, y, w, h = map(int, face[:4])
    if min(w, h) < 80 or x < 0 or y < 0 or x+w > frame.shape[1] or y+h > frame.shape[0]:
        return None
    rgb = cv2.resize(frame[y:y+h, x:x+w], (128, 128))[:, :, ::-1].astype(np.float32)
    rgb -= (151.2405, 119.5950, 107.8395)
    rgb /= (63.0105, 56.4570, 55.0035)
    _pad.setInput(np.ascontiguousarray(rgb.transpose(2, 0, 1)[None]))
    return float(_pad.forward().ravel()[0])


def _observations(image, live=False):
    global _detector, _recognizer
    import cv2
    import numpy as np
    frame = cv2.cvtColor(np.asarray(image), cv2.COLOR_RGB2BGR)
    with _lock:
        if _recognizer is None:
            detector, recognizer = [str(ROOT / (k + ".onnx")) for k in MODELS]
            _detector = cv2.FaceDetectorYN.create(detector, "", image.size, 0.85)
            _recognizer = cv2.FaceRecognizerSF.create(recognizer, "")
        _detector.setInputSize(image.size)
        _, faces = _detector.detect(frame)
        if faces is None:
            return []
        observations = []
        for face in faces[:32]:
            aligned = _recognizer.alignCrop(frame, face)
            vector = _recognizer.feature(aligned).flatten()
            item = dict(vector=(vector / np.linalg.norm(vector)).tolist())
            if live:
                # Project the nose offset onto the eye line to compensate for head tilt.
                a, b, nose = face[4:6], face[6:8], face[8:10]
                axis = b-a
                yaw = float((nose-(a+b)/2) @ axis / max(float(axis @ axis), 1))
                item.update(box=[float(v/s) for v,s in zip(face[:4], image.size*2)],
                            yaw=yaw, score=_live_score(frame, face))
            observations.append(item)
        return observations


def features(image):
    return [item["vector"] for item in _observations(image)]


def enroll(encoded):
    if encoded == "":
        return {"photo": "", "embedding": []}
    image = decode(encoded)
    vectors = features(image)
    if len(vectors) != 1:
        raise ValueError("Use a clear portrait with exactly one face.")
    output = BytesIO()
    image.save(output, "JPEG", quality=90)
    return {"photo": base64.b64encode(output.getvalue()).decode(), "embedding": vectors[0]}


def identify(encoded, students, live=False):
    import numpy as np
    known = [s for s in students if s.get("embedding")]
    if not known:
        if live:
            return [{k:v for k,v in item.items() if k != "vector"}
                    for item in _observations(decode(encoded), live=True)]
        raise ValueError("No face photos enrolled for this class. Use manual attendance or add photos.")
    matrix = np.asarray([s["embedding"] for s in known])
    observations = _observations(decode(encoded), live)
    for item in observations:
        scores = matrix @ item.pop("vector")
        order = scores.argsort()[::-1]
        best = order[0]
        # Reject weak or ambiguous matches. Similarity is not a probability.
        if not np.isfinite(scores).all() or scores[best] < 0.45 or (len(order) > 1 and scores[best] - scores[order[1]] < 0.06):
            continue
        student = known[best]
        item.update(roll=student["roll_no"], name=student["name"], similarity=round(float(scores[best]), 3))
    return observations


def match(encoded, students, seen):
    observations = identify(encoded, students)
    matched = []
    for item in observations:
        if "roll" in item and item["roll"] not in seen:
            matched.append(item)
            seen.add(item["roll"])
    return dict(matched=matched, faces_detected=len(observations), live_verified=False)
