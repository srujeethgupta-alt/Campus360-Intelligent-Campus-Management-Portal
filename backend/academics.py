"""Shared class register, gradebook and attendance reports."""
from collections import defaultdict
from datetime import date
from hashlib import sha256
import json

from flask import abort, g, jsonify, request
from .accounts import PRIVATE, ROLES, SUBJECTS, audit, identifier, number, section

SCORES = {"internal1": 20, "internal2": 20, "external": 100}


def day(value):
    try:
        parsed = date.fromisoformat(value)
        if parsed.isoformat() != value or parsed > date.today():
            raise ValueError()
    except (ValueError, TypeError):
        raise ValueError("Choose a valid class date up to today.") from None
    return value


def course(data):
    subject = data.get("subject")
    if subject not in SUBJECTS:
        raise ValueError("Choose a valid subject.")
    return subject


def roster(filters):
    students = g.db.find("students", omit=PRIVATE, **filters)
    return sorted([dict(roll_no=s["roll_no"], name=s["name"]) for s in students],
                  key=lambda s: s["roll_no"])


def register_data(filters, subject, when):
    rows = roster(filters)
    query = dict(roll_no=[s["roll_no"] for s in rows], subject=subject)
    if when:
        query["date"] = when
    saved = {r["roll_no"]: r for r in g.db.find("attendance" if when else "marks", **query)}
    fields = ("status",) if when else SCORES
    for row in rows:
        record = saved.get(row["roll_no"], {})
        row.update({field: record.get(field) for field in fields})
    version = sha256(json.dumps([subject, when, rows], sort_keys=True).encode()).hexdigest()
    return dict(rows=rows, version=version)


def summary(records):
    counts = defaultdict(lambda: [0, 0])
    for record in records:
        pair = counts[record["subject"]]
        pair[0] += record["status"] == "Present"
        pair[1] += 1
    result = []
    for subject in (*SUBJECTS, *sorted(set(counts) - set(SUBJECTS))):
        present, total = counts[subject]
        result.append(dict(subject=subject, present=present, total=total,
                           percentage=f"{100*present/total:.1f}%" if total else "—",
                           needed=max(0, 3*total - 4*present)))
    return result


def register(app, access, check_student, payload):
    @app.get("/students/<year>/<branch>")
    @access("admin", "faculty")
    def students(year, branch):
        return jsonify(roster(section(dict(year=year, branch=branch))))

    @app.get("/register")
    @access("admin", "faculty")
    def load():
        q = request.args
        return jsonify(register_data(section(q), course(q), day(q["date"]) if "date" in q else None))

    @app.post("/attendance/manual")
    @app.post("/marks")
    @app.post("/marks/section")
    @access("admin", "faculty", write=True)
    def save():
        data = payload()
        subject = course(data)
        attendance = request.path == "/attendance/manual"
        when = day(data.get("date")) if attendance else None
        records = [data] if request.path == "/marks" else data.get("records")
        if not isinstance(records, list) or not records or not all(isinstance(r, dict) for r in records):
            abort(400, "Select at least one student.")
        rolls = [identifier(r.get("roll_no")) for r in records]
        if len(set(rolls)) != len(rolls):
            abort(400, "Duplicate roll numbers in this submission.")
        if "year" in data or "branch" in data:
            filters = section(data)
        else:
            filters = section(check_student(rolls[0]))
        state = register_data(filters, subject, when)
        if "version" in data and data["version"] != state["version"]:
            abort(409, "This class has changed. Reload the roster before saving.")
        if not set(rolls).issubset({s["roll_no"] for s in state["rows"]}):
            abort(400, "One or more students are outside this class.")
        for roll, record in zip(rolls, records):
            doc = dict(roll_no=roll, subject=subject)
            if attendance:
                if record.get("status") not in ("Present", "Absent"):
                    abort(400, "Set each attendance entry to Present or Absent.")
                g.db.save("attendance", {**doc, "date": when, "status": record["status"]})
            else:
                if not all(key in record for key in SCORES):
                    abort(400, "Supply all three marks. Use null for pending scores.")
                for field, maximum in SCORES.items():
                    value = record[field]
                    if value is not None:
                        number(value, field, maximum)
                        if int(value) != value:
                            abort(400, "Marks must be whole numbers.")
                    doc[field] = value
                if all(doc[k] is None for k in SCORES):
                    g.db.delete("marks", roll_no=roll, subject=subject)
                else:
                    g.db.save("marks", doc)
        label = f"{filters['year']} {filters['branch'].upper()} · {subject}"
        if when:
            label += " · " + when
        audit(g.db, g.uid, "Attendance saved" if attendance else "Marks saved",
              f"{label} · {len(records)} students")
        return jsonify(status="success", count=len(records), **register_data(filters, subject, when))

    @app.get("/marks/<roll>")
    @access(*ROLES)
    def marks(roll):
        check_student(roll)
        return jsonify(g.db.find("marks", roll_no=roll))

    @app.get("/attendance/student/<roll>")
    @access(*ROLES)
    def attendance(roll):
        check_student(roll)
        return jsonify(summary(g.db.find("attendance", roll_no=roll)))

    @app.get("/attendance/history/<roll>")
    @access(*ROLES)
    def history(roll):
        check_student(roll)
        rows = g.db.find("attendance", roll_no=roll)
        return jsonify(sorted([dict(date=r["date"], subject=r["subject"], status=r["status"]) for r in rows],
                              key=lambda r: (r["date"], r["subject"]), reverse=True))

    @app.get("/attendance/section/<year>/<branch>")
    @access("admin", "faculty")
    def report(year, branch):
        rows = roster(section(dict(year=year, branch=branch)))
        records = defaultdict(list)
        for r in g.db.find("attendance", roll_no=[s["roll_no"] for s in rows]):
            records[r["roll_no"]].append(r)
        return jsonify([dict(roll=s["roll_no"], name=s["name"],
                             subjects={r["subject"]: r["percentage"] for r in summary(records[s["roll_no"]])})
                        for s in rows])
