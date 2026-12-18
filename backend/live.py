"""Ephemeral class scans. Keep challenge progress, never frames or face vectors."""
from collections import Counter
from dataclasses import dataclass, field
from secrets import choice, token_urlsafe
from threading import Lock
from time import monotonic

from flask import abort, g, jsonify, session

from . import vision
from .academics import course, day
from .accounts import section


@dataclass
class Turn:
    start: float
    last: float
    baseline: float
    direction: int = field(default_factory=lambda: choice((-1, 1)))
    phase: int = 0


@dataclass
class Scan:
    owner: tuple
    filters: dict
    last: float
    sequence: int = 0
    progress: dict = field(default_factory=dict)
    passed: set = field(default_factory=set)
    lock: Lock = field(default_factory=Lock)

    def advance(self, items, now):
        counts = Counter(i.get("roll") for i in items)
        faces, matched = [], []
        for item in items:
            roll = item.get("roll")
            face = {"box": item["box"], "status": "unknown"}
            faces.append(face)
            if not roll:
                continue
            if counts[roll] > 1:
                self.progress.pop(roll, None)
                face.update(status="duplicate")
                continue
            score = item["score"]
            if score is None or not 0.65 <= score <= 1:
                self.progress.pop(roll, None)
                face.update(status="closer" if score is None else "unverified")
                continue
            face.update(roll=roll, name=item["name"])
            if roll in self.passed:
                face.update(status="checked")
                continue
            yaw = item["yaw"]
            track = self.progress.get(roll)
            if not track or now - track.last > 4 or now - track.start > 20:
                if abs(yaw) > 0.10:
                    face.update(status="center")
                    continue
                track = self.progress[roll] = Turn(now, now, yaw)
            elapsed = now - track.last
            if elapsed >= 0.15:
                track.last = now
                if track.phase == 0 and abs(yaw) <= 0.10:
                    track.phase = 1
                elif track.phase == 1 and (yaw - track.baseline)*track.direction >= 0.15:
                    track.phase = 2
                elif track.phase == 2 and abs(yaw - track.baseline) <= 0.075 and now - track.start >= 0.8:
                    self.passed.add(roll)
                    self.progress.pop(roll)
                    matched.append({"roll": roll, "name": item["name"]})
                    face.update(status="checked")
                    continue
            # The front-camera preview is mirrored.
            turn = "left" if track.direction == 1 else "right"
            face["status"] = ("center", turn, "return")[track.phase]
        return {"faces": faces, "matched": matched, "checked": len(self.passed)}


def register(app, access, payload):
    scans = {}
    guard = Lock()

    def roster(filters):
        return g.db.find("students", **filters, omit=("photo", "password", "password_hash", "token"))

    @app.post("/attendance/live/<any(start,frame,stop):action>")
    @access("admin", "faculty")
    def live(action):
        data = payload()
        now = monotonic()
        owner = (g.role, g.uid, session.get("login_id"))
        with guard:
            for key in list(scans):
                if now - scans[key].last > 90:
                    del scans[key]
            if action == "start":
                filters = section(data)
                course(data)
                day(data.get("date"))
                students = roster(filters)
                if not students:
                    abort(400, "Choose a class with students before starting live attendance.")
                enrolled = sum(bool(s.get("embedding")) for s in students)
                if len(scans) >= 64:
                    abort(429, "Too many active scans. Close unused cameras and retry.")
                token = token_urlsafe(24)
                scans[token] = Scan(owner, filters, now)
                return jsonify(scan=token, enrolled=enrolled)
            token = data.get("scan")
            scan = scans.get(token) if isinstance(token, str) else None
            if not scan or scan.owner != owner:
                abort(409, "Scan expired. Reopen live attendance.")
            if action == "stop":
                del scans[token]
                return jsonify(status="stopped")
        with scan.lock:
            if type(data.get("sequence")) is not int or data["sequence"] != scan.sequence + 1:
                abort(409, "Frame order changed. Restart live attendance.")
            image = data.get("image")
            if not isinstance(image, str) or len(image) > 2_500_000:
                abort(400, "Send a valid, compressed camera frame.")
            items = vision.identify(image, roster(scan.filters), live=True)
            scan.sequence += 1
            scan.last = monotonic()
            return jsonify(scan.advance(items, scan.last))
