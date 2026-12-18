"""Offline webcam attendance. Confirm visible matches with Space. Q exits."""
import csv
from datetime import datetime
from pathlib import Path

OUTPUT = Path(__file__).with_name("attendance.csv")


def record(rolls, output=OUTPUT):
    now = datetime.now()
    existing = set()
    if output.exists():
        with output.open(encoding="utf-8-sig", newline="") as file:
            for row in csv.DictReader(file):
                if row["Time"].startswith(now.date().isoformat()):
                    existing.add(row["Roll Number"].upper())
    with output.open("a", newline="", encoding="utf8") as file:
        writer = csv.writer(file)
        if not file.tell():
            writer.writerow(["Roll Number", "Time", "Status"])
        for roll in sorted(set(rolls) - existing):
            writer.writerow([roll, now.isoformat(sep=" ", timespec="seconds"), "Present"])
            print("Recorded", roll)


if __name__ == "__main__":
    if __package__:
        from .predict_face import preview
    else:
        from predict_face import preview
    preview(record)
