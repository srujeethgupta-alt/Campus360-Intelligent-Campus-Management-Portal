"""Non-destructive import into existing student accounts. Defaults to a preview."""
import argparse
import base64
import csv
import sys
from datetime import datetime
from pathlib import Path

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    __package__ = "backend"

from .academics import day
from .accounts import SUBJECTS, audit
from .vision import enroll

ROOT = Path(__file__).resolve().parents[1]


def read_import(db, photos, attendance_file, subject="General"):
    students = {s["roll_no"].upper(): s for s in db.find("students")}
    updates, entries, skipped = {}, {}, []
    for folder in photos:
        for file in sorted(folder.glob("*")):
            if file.suffix.lower() not in (".png", ".jpg", ".jpeg", ".webp"):
                continue
            roll = file.stem.upper()
            if roll in updates:
                continue
            if roll not in students or students[roll].get("photo"):
                skipped.append(f"{file.name} (unknown ID or photo already exists)")
                continue
            try:
                data = enroll(base64.b64encode(file.read_bytes()).decode())
            except ValueError as exc:
                skipped.append(f"{file.name} ({exc})")
                continue
            updates[roll] = {**students[roll], **data}
    if attendance_file and attendance_file.exists():
        with attendance_file.open(encoding="utf-8-sig", newline="") as f:
            for i, row in enumerate(csv.DictReader(f), 2):
                roll = (row.get("Roll Number") or "").strip().upper()
                status = (row.get("Status") or "").strip().title()
                course = (row.get("Subject") or subject).strip()
                try:
                    when = day(datetime.fromisoformat(row.get("Time") or "").date().isoformat())
                    if roll not in students or status not in ("Present", "Absent") or course not in (*SUBJECTS, "General"):
                        raise ValueError()
                except ValueError:
                    skipped.append(f"CSV row {i} (invalid data or unknown ID)")
                    continue
                doc = dict(roll_no=students[roll]["roll_no"], subject=course, date=when)
                key = tuple(doc.values())
                if key in entries or db.one("attendance", **doc):
                    skipped.append(f"CSV row {i} (already recorded)")
                else:
                    entries[key] = dict(**doc, status=status)
    return list(updates.values()), list(entries.values()), skipped


def main():
    from .app import app
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", action="store_true", help="Save after validation")
    parser.add_argument("--subject", choices=(*SUBJECTS, "General"), default="General")
    parser.add_argument("--photos", type=Path, help="Folder containing portraits named by roll number")
    parser.add_argument("--csv", type=Path, default=ROOT / "model" / "attendance.csv")
    args = parser.parse_args()
    folders = [args.photos] if args.photos else [ROOT/"backend/dataset/CSBS", ROOT/"dataset/3-CSBS"]
    with app.config["STORE"].open(args.apply) as db:
        students, entries, skipped = read_import(db, folders, args.csv, args.subject)
        if args.apply:
            for student in students:
                db.save("students", student)
            for record in entries:
                db.save("attendance", record)
            if students or entries:
                audit(db, "CLI", "Dataset imported", f"{len(students)} photos, {len(entries)} attendance entries")
        print("Saved" if args.apply else "Preview only", len(students), "photos and", len(entries), "attendance entries")
        for reason in sorted(set(skipped)):
            print("Skipped", reason)


if __name__ == "__main__":
    main()
