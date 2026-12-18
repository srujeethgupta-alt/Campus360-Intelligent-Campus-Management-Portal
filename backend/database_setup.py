"""Safe initialization. Never clear existing records."""
from datetime import date, timedelta
import sys
from pathlib import Path

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    __package__ = "backend"

from .accounts import account, audit, SUBJECTS


def initialize(db, username, name, password):
    if db.find("admins", limit=1):
        raise ValueError("An administrator already exists.")
    admin = account("admin", dict(username=username, name=name, password=password))
    db.save("admins", admin)
    audit(db, username, "Portal set up", "Administrator created")
    return admin


def seed_demo(db, password):
    initialize(db, "admin", "Demo Admin", password)
    for i, name in enumerate(("Anita Shah", "Rohan Rao"), 1):
        db.save("faculty", account("faculty", dict(faculty_id=f"F00{i}", name=name,
                password=password, department="ACSE", email=f"faculty{i}@example.org")))
    names = ["Mira Das", "Kabir Rao", "Riya Sen", "Ayaan Shah", "Neha Kumar", "Devi Roy"]
    for i, name in enumerate(names, 1):
        roll = f"ST00{i}"
        db.save("students", account("student", dict(roll_no=roll, name=name, password=password,
                branch="csbs", year="3rd Year", department="ACSE", fee_balance=(i % 3)*1500,
                cgpa=round(9.4 - i * 0.3, 1), email=f"student{i}@example.org")))
        for j, subject in enumerate(SUBJECTS):
            db.save("marks", dict(roll_no=roll, subject=subject, internal1=20-i,
                    internal2=19-j, external=94-i*4-j))
            for k in range(1, 9):
                day = date.today() - timedelta(days=k)
                db.save("attendance", dict(roll_no=roll, subject=subject, date=day.isoformat(),
                        status="Absent" if (k+j+i) % (3+i) == 0 else "Present"))


if __name__ == "__main__":
    from getpass import getpass
    from .app import app
    password = getpass("New admin password (minimum 8 characters): ")
    with app.config["STORE"].open(True) as db:
        initialize(db, "admin", "Portal Admin", password)
    print("Created administrator 'admin'.")
