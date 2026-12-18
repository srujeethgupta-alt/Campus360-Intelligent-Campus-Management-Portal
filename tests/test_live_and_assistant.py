import base64
import io
from unittest import TestCase
from unittest.mock import patch

from PIL import Image

from tests.support import PORTRAITS, create_app
from backend import vision
from backend.live import Scan
from backend.assistant import attendance_line, grades
from backend.intents import model

CLASS = dict(year="3rd Year", branch="csbs", subject="ML", date="2026-01-01")


def face(roll, yaw=0, score=.95):
    return dict(roll=roll, name=roll, yaw=yaw, score=score, box=[.1,.1,.3,.4])


class ChallengeTests(TestCase):
    def setUp(self):
        self.scan = Scan(("faculty", "T1"), {}, 0)

    def test_two_people_complete_independent_prompts_only_once(self):
        with patch("backend.live.choice", side_effect=[1,-1]):
            for t in [0,.3]:
                result = self.scan.advance([face("A"), face("B")], t)
        self.assertEqual([f["status"] for f in result["faces"]],["left","right"])
        self.assertFalse(self.scan.advance([face("B",-.2),face("A",.2)],.6)["matched"])
        done = self.scan.advance([face("A"),face("B")],1)
        self.assertEqual({m["roll"] for m in done["matched"]},{"A","B"})
        self.assertEqual(done["checked"],2)
        self.assertFalse(self.scan.advance([face("A"),face("B")],1.3)["matched"])

    def test_static_frames_wrong_motion_low_scores_and_timeout(self):
        with patch("backend.live.choice",return_value=1):
            for i in range(6):
                self.assertFalse(self.scan.advance([face("A")],i*.5)["matched"])
            self.scan.advance([face("A",-.25)],3)
            self.assertFalse(self.scan.advance([face("A")],3.5)["matched"])
            self.scan.advance([face("A",.25)],4)
            self.assertFalse(self.scan.advance([face("A",0,.05)],4.5)["matched"])
            self.assertNotIn("A",self.scan.progress)
            for t,yaw in [(5,0),(5.5,0),(6,.2),(12,0)]:
                self.assertFalse(self.scan.advance([face("A",yaw)],t)["matched"])
        items=[face("B"),face("B"),face("C",score=None),dict(box=[0,0,.1,.2])]
        result=self.scan.advance(items,13)
        self.assertEqual([f["status"] for f in result["faces"]],["duplicate","duplicate","closer","unknown"])

    def test_three_portraits_detected_in_one_frame_and_not_accepted_as_live(self):
        if not all(path.is_file() for path in PORTRAITS):
            self.skipTest("Optional non-student portrait fixtures unavailable")
        photos = PORTRAITS
        frame=Image.new("RGB",(1200,540))
        roster=[]
        for i,file in enumerate(photos):
            with Image.open(file) as img:
                img.thumbnail((400,540))
                frame.paste(img,(400*i,0))
            data=vision.enroll(base64.b64encode(file.read_bytes()).decode())
            roster.append(dict(roll_no=str(i),name="Reference",**data))
        output=io.BytesIO()
        frame.save(output,"JPEG",quality=90)
        encoded=base64.b64encode(output.getvalue()).decode()
        observations=vision.identify(encoded,roster,live=True)
        self.assertEqual({f.get("roll") for f in observations},{"0","1","2"})
        self.assertEqual(len(observations),3)
        self.assertTrue(all(0 <= f["score"] < .65 for f in observations))
        result=self.scan.advance(observations,1)
        self.assertEqual(result["matched"],[])
        self.assertEqual([f["status"] for f in result["faces"]],["unverified"]*3)


class FeatureTests(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app=create_app(dict(DEMO=True,TESTING=True,MONGO_URI=None))
        cls.addClassCleanup(cls.app.demo_dir.cleanup)

    def login(self,role):
        c=self.app.test_client()
        self.assertEqual(c.post("/login",json=dict(role=role,demo=True)).status_code,200)
        return c

    def test_live_api_session_scope_replay_and_cleanup(self):
        base="/attendance/live/"
        c=self.login("faculty")
        self.assertEqual(self.login("student").post(base+"start",json=CLASS).status_code,403)
        self.assertEqual(c.post(base+"start",json=dict(CLASS,branch="ds")).status_code,400)
        with self.app.config["STORE"].open(True) as db:
            s=db.one("students",roll_no="ST001")
            db.save("students",dict(s,embedding=[1.0]))
        token=c.post(base+"start",json=CLASS).json["scan"]
        frame=dict(scan=token,sequence=1,image="camera")
        self.assertEqual(self.login("faculty").post(base+"frame",json=frame).status_code,409)
        before=c.get("/attendance/history/ST001").json
        with patch("backend.live.vision.identify",return_value=[face("ST001")]):
            self.assertEqual(c.post(base+"frame",json=frame).json["matched"],[])
            self.assertEqual(c.post(base+"frame",json=frame).status_code,409)
            self.assertEqual(c.post(base+"stop",json={"scan":token}).status_code,200)
            self.assertEqual(c.post(base+"frame",json=dict(frame,sequence=2)).status_code,409)
        self.assertEqual(c.get("/attendance/history/ST001").json,before)

    def test_academic_answers_and_privacy(self):
        c=self.login("student")
        def ask(q, **kwargs):
            return c.post("/assistant", json=dict(question=q,**kwargs))
        self.assertEqual(self.app.test_client().post("/assistant",json={}).status_code,401)
        self.assertEqual(ask("my marks",roll_no="ST002").status_code,403)
        self.assertIn("24/32",ask("show my attendance").json["answer"])
        self.assertIn("54.5%",ask("what if I miss 3 ML classes?").json["answer"])
        self.assertIn("next 12",ask("How many classes should I attend for 90% attendance?").json["answer"])
        result=ask("What external mark do I need for 85% in ML?").json
        self.assertIn("82/100",result["answer"])
        self.assertIn("81/100",ask("What about CD?",context=result["context"]).json["answer"])
        self.assertIn("Day 5",ask("make a 5 day study plan").json["answer"])
        self.assertEqual(ask("make a 500 day study plan").status_code,400)
        self.assertIn("9.1",ask("my CGPA").json["answer"])
        self.assertNotIn("ST002",ask("Show ST002 grades").json["answer"])
        self.assertIn("don’t have",ask("What assignments are due tomorrow?").json["answer"])
        self.assertEqual(ask("  ").status_code,400)
        self.assertEqual(ask("my marks",context=[]).status_code,400)
        self.assertEqual(model().predict("How did I score?"),"marks")

    def test_staff_and_empty_class(self):
        for role in ("admin","faculty"):
            c=self.login(role)
            def ask(question, branch="csbs"):
                return c.post("/assistant",json=dict(CLASS,branch=branch,question=question)).json["answer"]
            self.assertIn("113.5/140",ask("What are the average marks?"))
            self.assertIn("No students",ask("Who is below 75% attendance?", "ds"))
            self.assertIn("ST001",ask("Who is below 90% in ML?"))
            self.assertIn("6 enrolled",ask("How many students are enrolled?"))

    def test_boundary_cases(self):
        self.assertIn("miss 2",attendance_line(dict(subject="ML",present=62,total=80,percentage="77.5%"),75,None))
        self.assertIn("pending",grades([dict(subject="CN",internal1=0,internal2=None,external=None)],"CN","marks",""))
        self.assertIn("below 95%",grades([dict(subject="CN",internal1=1,internal2=2)],"CN","grade_goal","95%"))
