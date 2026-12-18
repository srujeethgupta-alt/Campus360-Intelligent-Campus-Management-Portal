"""Campus360 web application. Run with python backend/app.py or python -m backend.app."""
import argparse
import base64
import os
import secrets
import sys
import tempfile
from collections import deque
from datetime import date, timedelta
from functools import wraps
from pathlib import Path
from threading import Lock
from time import monotonic

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    __package__ = "backend"

from flask import Flask, Response, abort, g, jsonify, redirect, render_template, request, session
from werkzeug.exceptions import HTTPException
from . import vision
from .accounts import (BRANCHES, PRIVATE, ROLES, SUBJECTS, YEARS, account, audit, identifier,
                       public, section, set_password, verify)
from .database_setup import initialize, seed_demo
from .storage import Local, Mongo

BASE = Path(__file__).resolve().parent


def payload():
    data = request.get_json()
    if not isinstance(data, dict):
        abort(400, "Expected a JSON object.")
    return data


def access(*roles, write=False):
    def decorate(fn):
        @wraps(fn)
        def guarded(*args, **kwargs):
            from flask import current_app
            role = session.get("role")
            if role not in ROLES:
                abort(401, "Please sign in.")
            if role not in roles:
                abort(403, "You do not have access to this page.")
            kind, key = ROLES[role]
            with current_app.config["STORE"].open(write) as g.db:
                g.user = g.db.one(kind, **{key: session["uid"]})
                if not g.user or not g.user.get("token") or session.get("token") != g.user["token"]:
                    session.clear()
                    abort(401, "Your session expired. Please sign in again.")
                g.role, g.uid = role, session["uid"]
                return fn(*args, **kwargs)
        return guarded
    return decorate


def check_student(roll):
    if g.role == "student" and roll != g.uid:
        abort(403, "You can only view your own records.")
    student = g.db.one("students", roll_no=roll)
    if not student:
        abort(404, "Student not found.")
    return student


def sign_in(role, doc):
    session.clear()
    session.permanent = True
    uid = doc[ROLES[role][1]]
    session.update(role=role, uid=uid, token=doc["token"], login_id=secrets.token_hex(16))
    return jsonify(status="success", role=role, id=uid, roll=doc.get("roll_no"), branch=doc.get("branch"))


def create_app(config=None):
    app = Flask(__name__, template_folder=str(BASE.parent / "frontend"), static_folder=None)
    app.config.update(
        SECRET_KEY=os.getenv("PORTAL_SECRET") or secrets.token_hex(32),
        DATABASE=os.getenv("PORTAL_DB") or BASE / "instance" / "portal.sqlite3",
        MONGO_URI=os.getenv("PORTAL_MONGO_URI"), DEMO=False, MAX_CONTENT_LENGTH=9*1024*1024,
        PERMANENT_SESSION_LIFETIME=timedelta(hours=8), SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax", SESSION_COOKIE_SECURE=os.getenv("PORTAL_HTTPS") == "1",
    )
    app.config.update(config or {})
    demo = app.config["DEMO"]
    uri = app.config["MONGO_URI"]
    app.config["SESSION_COOKIE_NAME"] = "portal_demo" if demo else "portal_session"
    if demo:
        app.demo_dir = tempfile.TemporaryDirectory(prefix="smart-portal-")
        store = Local(Path(app.demo_dir.name) / "demo.sqlite3")
        with store.open(True) as db:
            seed_demo(db, secrets.token_urlsafe(20))
    else:
        store = Mongo(uri) if uri else Local(app.config["DATABASE"])
    app.config["STORE"] = store
    attempts = {}
    attempt_lock = Lock()

    @app.before_request
    def same_origin():
        if request.method not in ("GET", "HEAD", "OPTIONS"):
            if request.headers.get("Origin", request.host_url.rstrip("/")) != request.host_url.rstrip("/"):
                abort(403, "Cross-site requests are disabled.")
            if not request.is_json and request.headers.get("X-Portal") != "1":
                abort(415, "Send a JSON request.")

    @app.after_request
    def headers(response):
        response.headers.update({
            "Cache-Control": "no-store", "X-Content-Type-Options": "nosniff",
            "Referrer-Policy": "same-origin", "X-Frame-Options": "DENY",
            "Content-Security-Policy": "default-src 'self'; img-src 'self' data: blob:; media-src 'self' blob:; frame-ancestors 'none'; base-uri 'none'; form-action 'self'",
        })
        return response

    @app.errorhandler(Exception)
    def handle_error(exc):
        if isinstance(exc, HTTPException):
            code, message = exc.code, exc.description
        elif isinstance(exc, ValueError):
            code, message = 400, str(exc)
        else:
            app.logger.exception("Portal operation failed")
            code, message = 500, "Could not complete this operation. Please retry or check the server log."
        if code == 401 and request.path in ("/admin", "/faculty", "/student"):
            return redirect("/")
        return jsonify(status="fail", message=message, error=message), code

    @app.get("/<any(css,js,images):folder>/<path:filename>")
    def asset(folder, filename):
        from flask import send_from_directory
        return send_from_directory(BASE.parent / "frontend" / folder, filename)

    @app.get("/")
    def index():
        with store.open() as db:
            setup = not db.find("admins", limit=1)
        return render_template("index.html", setup=setup, demo=demo, branches=BRANCHES)

    @app.post("/setup")
    def setup():
        if uri or request.remote_addr not in ("127.0.0.1", "::1"):
            abort(403, "Run python -m backend.database_setup on the server to initialize the portal.")
        d = payload()
        with store.open(True) as db:
            doc = initialize(db, d.get("id"), d.get("name"), d.get("password"))
        return sign_in("admin", doc)

    @app.post("/login")
    def login():
        d = payload()
        role = d.get("role")
        if not isinstance(role, str) or role not in ROLES:
            abort(400, "Select a role.")
        kind, key = ROLES[role]
        shortcut = demo and d.get("demo") is True
        uid = {"admin": "admin", "faculty": "F001", "student": "ST001"}[role] if shortcut else identifier(d.get("id"))
        address = request.remote_addr
        with attempt_lock:
            now = monotonic()
            recent = attempts.setdefault(address, deque())
            while recent and recent[0] < now - 60:
                recent.popleft()
            if len(recent) >= 15:
                abort(429, "Too many sign-in attempts. Try again in a minute.")
            recent.append(now)
        with store.open(True) as db:
            doc = db.one(kind, **{key: uid})
            if not doc and role == "student":
                doc = db.one(kind, roll_no=uid.upper())
            if not doc or not (shortcut or verify(doc, d.get("password"))) or (
                    role == "student" and d.get("branch") and doc.get("branch") != str(d["branch"]).lower()):
                abort(401, "Check your role, ID and password.")
            if not doc.get("password_hash"):
                set_password(doc, d["password"], legacy=True)
                db.save(kind, doc)
        with attempt_lock:
            attempts.pop(address, None)
        return sign_in(role, doc)

    @app.post("/logout")
    def logout():
        session.clear()
        return jsonify(status="success")

    @app.post("/password")
    @access(*ROLES, write=True)
    def password():
        d = payload()
        if not verify(g.user, d.get("current")):
            abort(400, "Current password is incorrect.")
        set_password(g.user, d.get("password"))
        g.db.save(ROLES[g.role][0], g.user)
        return sign_in(g.role, g.user)

    @app.get("/<any(admin,faculty,student):role>")
    @access(*ROLES)
    def dashboard(role):
        if role != g.role:
            abort(403)
        return render_template(role + "_dashboard.html", role=role, user=public(g.user), uid=g.uid,
                               demo=demo, years=YEARS, branches=BRANCHES, subjects=SUBJECTS,
                               today=date.today().isoformat())

    @app.get("/admin/<any(students,faculty):kind>")
    @access("admin")
    def directory(kind):
        filters = {k: request.args[k] for k in ("year", "branch") if request.args.get(k)}
        if "branch" in filters:
            filters["branch"] = filters["branch"].lower()
        rows = g.db.find(kind, omit=PRIVATE, **filters)
        return jsonify(sorted(rows, key=lambda s: s["name"].casefold()))

    @app.get("/admin/<any(students,faculty):kind>/<uid>")
    @access("admin")
    def detail(kind, uid):
        doc = g.db.one(kind, **{ROLES["student" if kind == "students" else "faculty"][1]: uid})
        if not doc:
            abort(404, "Account not found.")
        return jsonify(public(doc))

    @app.post("/admin/<any(students,faculty):kind>")
    @app.route("/admin/<any(students,faculty):kind>/<uid>", methods=["PUT", "DELETE"])
    @access("admin", write=True)
    def manage(kind, uid=None):
        role = "student" if kind == "students" else "faculty"
        key = ROLES[role][1]
        creating = uid is None
        d = payload() if request.method != "DELETE" else {}
        if creating:
            uid = identifier(d.get(key))
            if role == "student":
                uid = uid.upper()
        current = g.db.one(kind, **{key: uid})
        if creating and current:
            abort(409, "That ID is already in use.")
        if not creating and not current:
            abort(404, "Account not found.")
        if request.method == "DELETE":
            g.db.delete(kind, **{key: uid})
            if role == "student":
                for table in ("attendance", "marks"):
                    g.db.delete(table, roll_no=uid)
            action = "Deleted"
        else:
            g.db.save(kind, account(role, d, current))
            action = "Created" if creating else "Updated"
        audit(g.db, g.uid, f"{action} {role}", uid)
        return jsonify(status="success")

    @app.get("/admin/activity")
    @access("admin")
    def activity():
        return jsonify(g.db.find("activity", limit=100))

    @app.get("/faculty/data/<uid>")
    @access("admin", "faculty")
    def faculty_data(uid):
        if g.role == "faculty" and g.uid != uid:
            abort(403)
        doc = g.db.one("faculty", faculty_id=uid)
        if not doc:
            abort(404)
        return jsonify(public(doc))

    @app.get("/student/data/<roll>")
    @access(*ROLES)
    def student_data(roll):
        return jsonify(public(check_student(roll)))

    @app.get("/student/photo/<roll>")
    @app.get("/student/image/<roll>/<branch>")
    @access(*ROLES)
    def photo(roll, branch=None):
        doc = check_student(roll)
        if not doc.get("photo"):
            abort(404, "Photo not found.")
        return Response(base64.b64decode(doc["photo"].split(",")[-1]), mimetype="image/jpeg")

    @app.get("/subjects")
    @access(*ROLES)
    def subjects():
        return jsonify(SUBJECTS)

    @app.post("/faculty/attendance")
    @app.post("/faculty/attendance/face")
    @access("admin", "faculty")
    def scan():
        if request.is_json:
            d = payload()
        else:
            if "image" not in request.files:
                abort(400, "Select a photo.")
            d = {**request.form, "image": base64.b64encode(request.files["image"].read()).decode()}
        students = g.db.find("students", **section(d), omit=("password", "password_hash", "token"))
        seen = d.get("already_matched", [])
        if not isinstance(seen, list) or not all(isinstance(v, str) for v in seen):
            abort(400, "Invalid scan list.")
        for student in students:
            if student.get("photo") and not student.get("embedding"):
                try:
                    student.update(vision.enroll(student["photo"]))
                except ValueError:
                    continue
        return jsonify(vision.match(d.get("image"), students, set(seen)))

    @app.post("/reload_faces")
    @access("admin", write=True)
    def reload_faces():
        loaded, skipped = [], []
        for student in g.db.find("students"):
            if not student.get("photo"):
                continue
            try:
                student.update(vision.enroll(student["photo"]))
            except ValueError:
                skipped.append(student["roll_no"])
                continue
            g.db.save("students", student)
            loaded.append(student["roll_no"])
        return jsonify(status="ok", loaded=len(loaded), skipped=skipped)

    @app.get("/debug/face")
    @access("admin")
    def face_status():
        rows = g.db.find("students", omit=("photo", "password", "password_hash", "token"))
        return jsonify(total_students_in_db=len(rows), encodings_loaded=sum(bool(s.get("embedding")) for s in rows))

    from .academics import register
    register(app, access, check_student, payload)
    from . import live, assistant
    live.register(app, access, payload)
    assistant.register(app, access, payload)
    return app


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--demo", action="store_true", help="Use a disposable, fictional roster.")
    parser.add_argument("--port", type=int, default=5000)
    parser.add_argument("--open", action="store_true", help="Open the local portal in the default browser")
    args = parser.parse_args()
    from werkzeug.serving import make_server
    portal = create_app({"DEMO": args.demo})
    server = make_server("127.0.0.1", args.port, portal, threaded=True)
    url = f"http://127.0.0.1:{server.server_port}/"
    print("Campus360 – Intelligent Campus Management Portal" + (" (temporary demo)" if args.demo else ""), url, flush=True)
    if args.open:
        import webbrowser
        webbrowser.open(url)
    server.serve_forever()
else:
    app = create_app()


