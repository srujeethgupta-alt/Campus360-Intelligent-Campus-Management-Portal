"""Offline recognition preview. Press Q to quit. No changes to the portal."""
import base64
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_FOLDER = ROOT / "dataset" / "3-CSBS"
if __name__ == "__main__":
    sys.path.insert(0, str(ROOT))

from backend.vision import enroll, match


def references(folder):
    students = []
    for path in sorted(folder.glob("*")):
        if path.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp"):
            try:
                enrollment = enroll(base64.b64encode(path.read_bytes()).decode())
            except ValueError as exc:
                print("Skipped", path.name, exc)
                continue
            students.append(dict(roll_no=path.stem.upper(), name=path.stem, embedding=enrollment["embedding"]))
    if not students:
        raise ValueError("No usable reference portraits in " + str(folder))
    return students


def predict(raw, students):
    return match(base64.b64encode(raw).decode(), students, set())


def preview(on_confirm=None):
    import cv2
    students = references(DEFAULT_FOLDER)
    cap = cv2.VideoCapture(0)
    try:
        if not cap.isOpened():
            raise RuntimeError("Camera unavailable. Check permissions or use the portal photo upload.")
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            result = predict(cv2.imencode(".jpg", frame)[1].tobytes(), students)
            rolls = [s["roll"] for s in result["matched"]]
            cv2.putText(frame, ", ".join(rolls) or "No match", (12, 35),
                        cv2.FONT_HERSHEY_SIMPLEX, .8, (0, 220, 120), 2)
            cv2.imshow("Q to exit" + (" | Space to confirm" if on_confirm else ""), frame)
            key = cv2.waitKey(1) & 255
            if key == ord("q"):
                break
            if key == 32 and on_confirm and rolls:
                on_confirm(rolls)
    finally:
        cap.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    preview()
