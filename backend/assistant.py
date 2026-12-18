"""Read-only academic answers. The model chooses a task, never a database query."""
import math
import re
from datetime import date, timedelta

from flask import abort, g, jsonify

from .academics import SCORES, roster, summary
from .accounts import ROLES, SUBJECTS, clean, section
from .intents import model

INTENTS = {"attendance", "target", "marks", "grade_goal", "plan", "profile"}
SUBJECT_NAMES = {"machine learning":"ML", "compiler design":"CD", "computer networks":"CN"}
FOLLOW = re.compile(r"(?:and |what about |how about |for |in )?(?:ml|cd|cn|fca|all subjects|overall)(?: too)?[ ?.!]*")
LIMIT = sum(SCORES.values())


def classify(question, context):
    text = question.lower()
    for name, code in SUBJECT_NAMES.items():
        text = text.replace(name, code.lower())
    codes = [s for s in SUBJECTS if re.search(r"\b"+s.lower()+r"\b", text)]
    follow = FOLLOW.fullmatch(text)
    if len(codes) > 1:
        return "one_subject", None
    subject = codes[0] if codes else None
    if follow and context.get("intent") in INTENTS:
        return context["intent"], subject
    if not subject and context.get("subject") in SUBJECTS and re.match(r"(and |what if |how about |what about |in that )", text):
        subject = context["subject"]
    if re.search(r"\b(assignments?|deadlines?|holidays?|timetable|exam dates?|schedule for tomorrow|weather|passwords?)\b", text) and not re.search("study|revision", text):
        return "help", None
    intent = model().predict(text)
    if re.search(r"\b(miss|skip|bunk|attend)\s+(?:the |next )*\d+|can i (?:be absent|miss|skip|bunk)", text):
        intent = "target"
    elif "%" in text and re.search(r"marks?|score|external|exam|grades?", text):
        intent = "grade_goal"
    elif re.search(r"\b(attendance|classes|lectures)\b", text) and re.search(r"below|reach|target|need|shortage|skip|bunk", text):
        intent = "target"
    return intent, subject


def window(text):
    today = date.today()
    match = re.search(r"(?:past|last)\s+(\d+)\s+days?", text)
    if match:
        n = int(match[1])
        if not 1 <= n <= 3650:
            raise ValueError("Choose a range of 1 to 3650 days.")
        return (today - timedelta(days=n-1)).isoformat(), f"last {n} days"
    if "this month" in text:
        return today.replace(day=1).isoformat(), "this month"
    if "today" in text:
        return today.isoformat(), "today"
    if "this week" in text:
        return (today-timedelta(days=today.weekday())).isoformat(), "this week"
    return "", "all recorded dates"


def percent(text, default):
    match = re.search(r"(\d+(?:\.\d+)?)\s*(?:%|percent)", text)
    if match and (not match[1].isdigit() or not 1 <= int(match[1]) <= 100):
        raise ValueError("Use a whole percentage between 1 and 100.")
    return int(match[1]) if match else default


def attendance_line(r, goal, change):
    p,t = r["present"], r["total"]
    base = f"{r['subject']} · {p}/{t} attended ({r['percentage']})"
    if change:
        n = int(change[2])
        if not 1 <= n <= 1000:
            raise ValueError("Choose 1 to 1000 future classes.")
        attend = change[1] == "attend"
        return f"{base}. If you {change[1]} {n}, your rate becomes {100*(p + n*attend)/(t+n):.1f}%."
    if not goal:
        return base
    deficit = goal*t - 100*p
    if deficit > 0:
        if goal == 100:
            return base + ". Past absences prevent reaching exactly 100%."
        count = math.ceil(deficit/(100-goal))
        return f"{base}. Attend the next {count} in a row to reach {goal}%."
    count = (100*p)//goal - t
    return f"{base}. You can miss {count} more and stay at or above {goal}%."


def student_attendance(records, subject, text, intent):
    start, period = window(text) if intent == "attendance" else ("", "all recorded dates")
    rows = [r for r in records if r["date"] >= start and (not subject or r["subject"]==subject)]
    if not rows:
        return "No classes recorded for this selection.", period
    if re.search(r"\b(absent|absences|missed)\b", text) and intent=="attendance":
        missed = sorted((f"{r['date']} · {r['subject']}" for r in rows if r["status"]=="Absent"), reverse=True)
        return "\n".join([f"{len(missed)} absences." + (" Showing the most recent 12." if len(missed)>12 else ""), *missed[:12]]), period
    goal = percent(text,75) if intent=="target" else None
    change = re.search(r"\b(miss|skip|attend|bunk)\s+(?:the |next )*(\d+)",text)
    details = [attendance_line(r, goal, change) for r in summary(rows) if r["total"]]
    if not subject:
        present = sum(r["status"]=="Present" for r in rows)
        details.insert(0, f"Overall · {present}/{len(rows)} classes ({100*present/len(rows):.1f}%).")
        if change:
            details.insert(1, "Each projection applies to that subject separately.")
    return "\n".join(details), period


def total(mark):
    if all(mark.get(k) is not None for k in SCORES):
        return sum(mark[k] for k in SCORES)
    return None


def grades(marks, subject, intent, text):
    if intent == "grade_goal":
        goal = percent(text, None)
        if not subject or not goal:
            return "Include a subject and target, for example “What external mark do I need for 85% in ML?”"
        item = next((r for r in marks if r["subject"]==subject), {})
        if item.get("internal1") is None or item.get("internal2") is None:
            return f"I need both {subject} internal marks to calculate the external score."
        internal = item["internal1"] + item["internal2"]
        required = max(0, math.ceil(goal*LIMIT/100) - internal)
        result = f"{subject} · Your internal marks total {internal}/40. "
        if required > 100:
            return result+f"Even 100/100 on the external would give {(internal+100)*100/LIMIT:.1f}%, below {goal}%."
        result += f"The minimum external mark for {goal}% is {required}/100."
        if item.get("external") is not None:
            result += f" Your recorded external mark is {item['external']}/100."
        return result
    lines = []
    for m in sorted(marks, key=lambda r: (total(r) is None, total(r) or 0)):
        if subject and m["subject"] != subject:
            continue
        points = total(m)
        status = f"{points}/{LIMIT} ({100*points/LIMIT:.1f}%)" if points is not None else "Pending"
        values = [str(m[k]) if m.get(k) is not None else "pending" for k in SCORES]
        lines.append(f"{m['subject']} · {status}. Internals {values[0]}, {values[1]}. External {values[2]}.")
    return "\n".join(lines) or "No marks posted for this selection yet."


def study_plan(points, subject, text):
    match = re.search(r"(\d+)[ -]days?", text)
    n = int(match[1]) if match else 7
    if not 1 <= n <= 14:
        raise ValueError("Choose a study plan between 1 and 14 days.")
    order = [subject] if subject else sorted(SUBJECTS, key=lambda s: points.get(s, LIMIT+1))
    lines = [f"{n}-day revision plan · 45 minutes per day."]
    if not subject:
        lines.append("Lower completed scores come first." if points else "No complete scores yet, so subjects rotate equally.")
    tasks = ["Recall the main ideas without notes, then check gaps.",
             "Solve five practice questions and log each mistake.",
             "Teach the hardest concept aloud and make five flashcards.",
             "Try a timed exercise, then correct it using your notes."]
    for i in range(n):
        task = tasks[(i+i//len(order))%len(tasks)] if len(order)>1 else tasks[i%len(tasks)]
        lines.append(f"Day {i+1} · {order[i%len(order)]} — {task}")
    return "\n".join(lines)


def class_answer(filters, intent, subject, text):
    people = roster(filters)
    if not people:
        return "No students enrolled in this section.", "Class roster"
    if intent == "profile":
        return f"This section has {len(people)} enrolled students.", "Class roster"
    rolls = [s["roll_no"] for s in people]
    query = dict(roll_no=rolls)
    if subject:
        query["subject"] = subject
    if intent in ("marks","grade_goal","plan"):
        if intent=="grade_goal":
            return "Grade targets are calculated in each student's own assistant.", "Gradebook"
        marks = g.db.find("marks", **query)
        if intent=="plan":
            scores = {}
            for mark in marks:
                if total(mark) is not None:
                    scores.setdefault(mark["subject"],[]).append(total(mark))
            return study_plan({k:sum(v)/len(v) for k,v in scores.items()}, subject, text), "Class marks"
        lines=[]
        for code in [subject] if subject else SUBJECTS:
            complete = {r["roll_no"]:total(r) for r in marks if r["subject"]==code and total(r) is not None}
            pending = [p["name"] for p in people if p["roll_no"] not in complete]
            avg = f"Class average {sum(complete.values())/len(complete):.1f}/{LIMIT}" if complete else "No complete marks"
            lines.append(f"{code} · {avg}. Pending {len(pending)}.")
            if pending and re.search("missing|pending",text):
                lines.append(", ".join(pending[:20])+(" …" if len(pending)>20 else ""))
        return "\n".join(lines), "Gradebook"
    start,period = window(text)
    records = [r for r in g.db.find("attendance", **query) if r["date"] >= start]
    if not records:
        return "No classes recorded for this selection.", period
    if intent=="target" or re.search("lowest|below|at risk",text):
        goal = percent(text,75)
        by_roll = {}
        for r in records:
            by_roll.setdefault(r["roll_no"],[]).append(r)
        rows = []
        for p in people:
            for r in summary(by_roll.get(p["roll_no"],[])):
                if r["present"]*100 < goal*r["total"]:
                    rows.append(f"{p['name']} ({p['roll_no']}) · {r['subject']} {r['percentage']}")
        return "\n".join([f"{len(rows)} student–subject records below {goal}%.",*rows[:25]]+
                         (["Showing the first 25. See Reports for all results."] if len(rows)>25 else [])),period
    return "\n".join(f"{r['subject']} · Present for {r['present']} of {r['total']} recorded entries ({r['percentage']})."
                     for r in summary(records) if r["total"]),period


def register(app, access, payload):
    @app.post("/assistant")
    @access(*ROLES)
    def ask():
        d = payload()
        text = clean(d.get("question"), "question", 400).lower()
        if any(k in d for k in ("roll_no","uid","role","student","id")):
            abort(403, "The assistant uses your signed-in account.")
        context = d.get("context", {})
        if not isinstance(context,dict) or not isinstance(context.get("intent",""),str):
            abort(400, "Invalid conversation context.")
        intent,subject = classify(text,context)
        if FOLLOW.fullmatch(text) and type(context.get("goal")) is int and 1 <= context["goal"] <= 100:
            text += f" {context['goal']}%"
        if intent=="one_subject":
            return jsonify(answer="Please ask about one subject at a time, or ask for all subjects.",context={})
        if intent not in INTENTS:
            return jsonify(answer="I can check attendance, marks, academic targets and revision plans. I don’t have assignment deadlines or exam dates. Try a suggested question below.",context={})
        if g.role!="student":
            filters = section(d)
            answer,source = class_answer(filters,intent,subject,text)
            source = f"{filters['year']} {filters['branch'].upper()} · {source}"
        elif intent in ("attendance","target"):
            answer,period = student_attendance(g.db.find("attendance",roll_no=g.uid),subject,text,intent)
            source = "Your attendance · "+period
        elif intent=="profile":
            s = g.user
            cgpa = s.get("cgpa")
            fee = s.get("fee_balance")
            answer = f"{g.uid} · {s['year']} {s['branch'].upper()}\nCGPA · {cgpa if cgpa is not None else 'Pending'}\nFee balance · "+(f"₹{fee:,.2f}" if fee is not None else "Unrecorded")
            source = "Your profile"
        else:
            marks = g.db.find("marks",roll_no=g.uid)
            points = {r["subject"]:total(r) for r in marks if total(r) is not None}
            answer = study_plan(points,subject,text) if intent=="plan" else grades(marks,subject,intent,text)
            source = "Your marks · suggested plan" if intent=="plan" else "Your marks"
        goal = percent(text,None) if intent in ("grade_goal","target") else None
        return jsonify(answer=answer, source=source, context=dict(intent=intent, subject=subject, goal=goal))
