import base64
import secrets
from datetime import date, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from tests.support import PORTRAITS, create_app
from backend.import_datasets import read_import
from backend.academics import summary
from model.attendance import record

CLASS = dict(year="3rd Year", branch="csbs", subject="ML")
TODAY = date.today().isoformat()
PWD = secrets.token_urlsafe(18)
ACCOUNT = dict(name="Test User", password=PWD)
MARK = dict(roll_no="S1", internal1=0, internal2=15, external=70)


class PortalTests(TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.config = dict(TESTING=True, DATABASE=Path(tmp.name)/"local.sqlite3", MONGO_URI=None)
        self.app = create_app(self.config)
        self.admin = self.app.test_client()
        self.assertEqual(self.admin.post("/setup", json=dict(**ACCOUNT, id="admin")).status_code, 200)

    def student(self, roll="S1", branch="csbs"):
        data = dict(**ACCOUNT, roll_no=roll, branch=branch, year="3rd Year")
        self.assertEqual(self.admin.post("/admin/students", json=data).status_code, 200)

    def login(self, role, uid, password=PWD, app=None):
        client = (app or self.app).test_client()
        self.assertEqual(client.post("/login", json=dict(role=role, id=uid, password=password)).status_code, 200)
        return client

    def test_bootstrap_roles_and_logout(self):
        c = self.app.test_client()
        self.assertEqual(c.post("/setup", json=dict(id="other", **ACCOUNT)).status_code, 400)
        self.assertEqual(c.get("/admin?id=admin").status_code, 302)
        self.assertEqual(c.get("/frontend/admin_dashboard.html").status_code, 404)
        for route in ("/admin/students", "/student/photo/S1", "/debug/face", "/marks/S1"):
            self.assertEqual(c.get(route).status_code, 401)
        self.assertEqual(c.post("/login", json=dict(role="admin", demo=True, id="admin")).status_code, 401)
        self.assertEqual(self.admin.post("/logout", json={}, headers={"Origin":"https://elsewhere.test"}).status_code, 403)
        self.admin.post("/logout", json={})
        self.assertEqual(self.admin.get("/admin/activity").status_code, 401)

    def test_privacy_password_reset_and_reuse(self):
        self.student()
        self.student("S2")
        c = self.login("student", "s1")
        for route in ("/admin/students", "/faculty", "/student/data/S2", "/marks/S2",
                      "/attendance/history/S2", "/student/photo/S2", "/students/3rd%20Year/csbs"):
            self.assertEqual(c.get(route).status_code, 403)
        self.assertEqual(c.post("/attendance/manual", json={}).status_code, 403)
        self.assertEqual(c.post("/marks", json=MARK).status_code, 403)
        for route in ("/admin/students", "/admin/students/S1", "/student/data/S1"):
            self.assertNotIn("password", self.admin.get(route).text)
        with self.app.config["STORE"].open() as db:
            doc = db.one("students", roll_no="S1")
            self.assertNotIn("password", doc)
            self.assertNotEqual(doc["password_hash"], PWD)
        self.assertEqual(self.admin.put("/admin/students/S1", json={"password":"", "name":"Edited"}).status_code, 200)
        self.assertEqual(c.get("/student/data/S1").json["name"], "Edited")
        replacement = secrets.token_urlsafe(18)
        self.admin.put("/admin/students/S1", json={"password":replacement})
        self.assertEqual(c.get("/student/data/S1").status_code, 401)
        self.login("student","S1",replacement)

    def test_attendance_idempotency_stale_edits_and_rollback(self):
        self.student()
        self.student("S2")
        self.student("S3","ds")
        self.admin.post("/admin/faculty", json=dict(**ACCOUNT, faculty_id="F1"))
        c = self.login("faculty", "F1")
        query = dict(**CLASS, date=TODAY)
        state = c.get("/register", query_string=query).json
        record = dict(roll_no="S1",status="Present")
        def save(records, **extra):
            return c.post("/attendance/manual",json={**query,"records":records,**extra})
        self.assertEqual(save([record, dict(roll_no="S2",status="Other")]).status_code,400)
        self.assertEqual(c.get("/attendance/history/S1").json,[])
        self.assertEqual(save([record,record]).status_code,400)
        self.assertEqual(save([record],subject="UNKNOWN").status_code,400)
        self.assertEqual(save([record],date=(date.today()+timedelta(days=1)).isoformat()).status_code,400)
        self.assertEqual(save([dict(record,roll_no="S3")]).status_code,400)
        self.assertEqual(save([record],version=state["version"]).status_code,200)
        self.assertEqual(save([record],version=state["version"]).status_code,409)
        self.assertEqual(save([dict(record,status="Absent")]).status_code,200)
        self.assertEqual(len(c.get("/attendance/history/S1").json),1)
        row = c.get("/attendance/student/S1").json[1]
        self.assertEqual((row["total"],row["present"],row["needed"]),(1,0,3))
        self.assertEqual(c.get("/attendance/section/3rd%20Year/csbs").json[0]["subjects"]["ML"],"0.0%")
        self.assertEqual(c.get("/admin/activity").status_code,403)
        self.assertEqual(self.admin.get("/admin/activity").json[0]["action"],"Attendance saved")

    def test_marks_persistence_validation_and_delete(self):
        self.student()
        self.student("S2")
        for bad in (101, -1, 5.7, True, "90"):
            bad_row = dict(MARK,roll_no="S2",external=bad)
            resp = self.admin.post("/marks/section",json=dict(**CLASS,records=[MARK,bad_row]))
            self.assertEqual(resp.status_code,400)
        self.assertEqual(self.admin.get("/marks/S1").json,[])
        self.assertEqual(self.admin.post("/marks",json=dict(MARK,subject="ML",external=None)).status_code,200)
        c = self.login("student","S1",app=create_app(self.config))
        result=c.get("/marks/S1").json[0]
        self.assertEqual(result["internal1"],0)
        self.assertIsNone(result["external"])
        self.admin.delete("/admin/students/S1",json={})
        self.student()
        self.assertEqual(c.get("/marks/S1").status_code,401)
        self.assertEqual(self.admin.get("/marks/S1").json,[])

    def test_faces_and_dataset_import(self):
        if not all(path.is_file() for path in PORTRAITS[:2]):
            self.skipTest("Optional non-student portrait fixtures unavailable")
        roll = PORTRAITS[0].stem.upper()
        self.student(roll)
        folder = PORTRAITS[0].parent
        source = self.config["DATABASE"].with_suffix(".csv")
        source.write_text(f"Roll Number,Time,Status\n{roll},{TODAY},Present\n", encoding="utf8")
        with self.app.config["STORE"].open(True) as db:
            students, entries, _ = read_import(db,[folder],source)
            self.assertEqual(len(students),1)
            self.assertEqual(len(entries),1)
            db.save("students",students[0])
            db.save("attendance",entries[0])
            self.assertEqual(read_import(db,[folder],source)[:2],([],[]))
        def scan(file,seen=None):
            image=base64.b64encode((folder/file).read_bytes()).decode()
            return self.admin.post("/faculty/attendance/face", json=dict(**CLASS,image=image,already_matched=seen or []))
        self.assertEqual(scan(PORTRAITS[0].name).json["matched"][0]["roll"],roll)
        self.assertEqual(scan(PORTRAITS[1].name).json["matched"],[])
        self.assertEqual(scan(PORTRAITS[0].name,[roll]).json["matched"],[])
        self.assertEqual(len(self.admin.get("/attendance/history/"+roll).json),1)
        self.assertEqual(self.admin.put("/admin/students/"+roll,json={"photo":"broken"}).status_code,400)
        self.assertEqual(self.admin.get("/student/photo/"+roll).mimetype,"image/jpeg")
        self.assertEqual(self.admin.put("/admin/students/"+roll,json={"photo":""}).status_code,200)
        self.assertEqual(self.admin.get("/student/photo/"+roll).status_code,404)

    def test_input_and_session_changes(self):
        for body in ([],{},dict(**ACCOUNT,roll_no="a/b"),dict(**ACCOUNT,roll_no="BAD",year="3rd Year",branch="csbs",cgpa=11)):
            self.assertEqual(self.admin.post("/admin/students", json=body).status_code,400)
        self.student()
        self.assertEqual(self.admin.post("/admin/students",json=dict(**ACCOUNT,roll_no="s1")).status_code,409)
        c = self.login("admin","admin")
        self.assertEqual(c.post("/password",json=dict(current=PWD,password=secrets.token_urlsafe(18))).status_code,200)
        self.assertEqual(self.admin.get("/admin/students").status_code,401)
        self.assertEqual(c.get("/admin/students").status_code,200)

    def test_offline_daily_duplicates_and_target(self):
        output=self.config["DATABASE"].with_suffix(".csv")
        record(["S1"],output)
        record(["S1"],output)
        self.assertEqual(len(output.read_text().splitlines()),2)
        rows=[dict(subject="CD",status=s) for s in ("Present","Present","Absent")]
        self.assertEqual(summary(rows)[0]["needed"],1)
        self.assertEqual(summary([])[0]["percentage"],"—")
