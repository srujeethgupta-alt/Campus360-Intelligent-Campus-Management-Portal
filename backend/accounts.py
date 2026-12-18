import math
import re
import secrets
from datetime import datetime, timezone

from werkzeug.security import generate_password_hash, check_password_hash
from . import vision

ROLES = {"admin": ("admins", "username"), "faculty": ("faculty", "faculty_id"),
         "student": ("students", "roll_no")}
YEARS = ("1st Year", "2nd Year", "3rd Year", "4th Year")
BRANCHES = ("csbs", "aiml", "cs", "ds", "iot")
SUBJECTS = ("CD", "ML", "FCA", "CN")
PRIVATE = ("password", "password_hash", "token", "photo", "embedding")


def audit(db, actor, action, detail):
    now = datetime.now(timezone.utc).isoformat(timespec="milliseconds")
    db.save("activity", dict(event_id=now + "-" + secrets.token_hex(4), time=now,
                             actor=actor, action=action, detail=detail))


def clean(value, label, maximum=100):
    if not isinstance(value, str) or not value.strip() or len(value.strip()) > maximum:
        raise ValueError(f"Enter a valid {label} (up to {maximum} characters).")
    return value.strip()


def identifier(value):
    if not isinstance(value, str) or not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_@.\-]{0,63}", value.strip()):
        raise ValueError("Use a valid ID starting with a letter or number.")
    return value.strip()


def section(data):
    year = data.get("year")
    branch = clean(data.get("branch"), "branch").lower()
    if year not in YEARS or branch not in BRANCHES:
        raise ValueError("Choose a valid year and branch.")
    return dict(year=year, branch=branch)


def set_password(doc, password, legacy=False):
    if not isinstance(password, str) or not password.strip() or len(password) > 256 or (not legacy and len(password) < 8):
        raise ValueError("Choose a password of 8 to 256 characters.")
    doc.pop("password", None)
    doc.update(password_hash=generate_password_hash(password), token=secrets.token_hex(16))


def verify(doc, password):
    if not doc or not isinstance(password, str) or not password.strip() or len(password) > 256:
        return False
    if doc.get("password_hash"):
        return check_password_hash(doc["password_hash"], password)
    return secrets.compare_digest(str(doc.get("password", "")).encode(), password.encode())


def number(value, label, maximum):
    if type(value) not in (int, float) or not 0 <= value <= maximum or not math.isfinite(value):
        raise ValueError(f"{label} must be between 0 and {maximum}.")
    return value


def account(role, data, current=None):
    key = ROLES[role][1]
    doc = dict(current or {key: identifier(data.get(key))})
    if not current and role == "student":
        doc[key] = doc[key].upper()
    doc["name"] = clean(data.get("name", doc.get("name")), "full name")
    if not current or data.get("password"):
        set_password(doc, data.get("password"))
    for field in ("email", "phone", "department"):
        if field in data:
            doc[field] = clean(data[field], field, 150) if data[field] else ""
    if doc.get("email") and not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", doc["email"]):
        raise ValueError("Enter a valid email address.")
    if doc.get("phone") and not re.fullmatch(r"[+()0-9 .-]{6,24}", doc["phone"]):
        raise ValueError("Enter a valid phone number.")
    if role == "student":
        doc.update(section({**doc, **data}))
        for field, maximum in (("cgpa", 10), ("fee_balance", 100000000)):
            if field in data:
                doc[field] = None if data[field] is None else number(data[field], field, maximum)
        if "photo" in data:
            doc.update(vision.enroll(data["photo"]))
    return doc


def public(doc):
    return {**{k: v for k, v in doc.items() if k not in PRIVATE}, "has_photo": bool(doc.get("photo"))}
