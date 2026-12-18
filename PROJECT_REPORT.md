# Campus360 – Intelligent Campus Management Portal

> This technical report describes the original demonstration. See the [audit](docs/CAMPUS360_PROJECT_AUDIT_REPORT.md) for deployment risks and the [cleanup report](docs/PROJECT_CLEANUP_REPORT.md) for the current test results. The published repository excludes private portraits and attendance records.

**Technical project report · 18 December 2026**

## Abstract

Campus360 is a college web application that brings attendance, marks and academic guidance into one system. Faculty can use a camera to check several students in the same frame, review the suggested entries and save a class register. Students can ask how an absence would affect their attendance or what external exam score they need to reach a target. The application runs locally on Windows and uses the same saved records for its dashboards and academic assistant.

**The project is ready for a supervised demonstration.** All 14 automated tests and a separate Chrome workflow passed. The system matched three enrolled portraits in a single test image and rejected all three as live attendance. A classroom pilot is still needed to measure how often the camera accepts the wrong person, rejects a genuine student or fails under ordinary classroom conditions.

## 1. Problem and objectives

A register needs to distinguish a confirmed absence from an entry that nobody has checked. A gradebook faces a similar problem when a missing score appears as zero. Both errors affect the advice a student receives. A camera adds another risk because a recognizable photograph can match a student who is elsewhere.

Campus360 addresses these problems by keeping unmarked entries and pending scores distinct, separating identity matching from liveness checks, and giving staff the final decision on attendance. The assistant then uses the saved results to explain the consequences of a student's choices.

The project has four objectives.

- Give administrators, faculty and students access to the records appropriate to their roles.
- Let faculty check multiple faces while preserving a manual path for anyone who cannot or chooses not to use the camera.
- Protect the register from duplicate entries, invalid scores and conflicting dashboard edits.
- Give students and faculty answers they can verify from attendance counts and assessment marks.

## 2. Users and functional scope

| Role | Main activities |
| --- | --- |
| Administrator | Create and edit accounts, manage approved portraits, search directories, inspect recent changes and export reports. |
| Faculty | Select a class, record or correct attendance, enter marks, review student histories and identify subjects below the attendance target. |
| Student | View personal attendance, marks, CGPA and fee balance. Download history and ask the assistant about academic targets. |

The demonstration includes six fictional students and two faculty accounts. It starts without portraits so the camera can run in preview mode without assigning identities. The permanent database starts empty and requires the first administrator to create an account locally.

**Scope.** The application covers four configured subjects, CD, ML, FCA and CN. It stores one attendance entry per student, subject and calendar day. Two separate periods of the same subject on a single day currently share that entry. The system displays fee balances but does not process payments.

## 3. Architecture and data flow

The browser presents role-specific dashboards using HTML, CSS, JavaScript and Jinja templates. A Python Flask server checks each request, applies the academic rules and controls database access. OpenCV runs the camera models on the server. The academic assistant uses NumPy for local text classification and Python functions for calculations.

```mermaid
flowchart TD
    A["Student, faculty or admin dashboard"] --> B["Flask session and role checks"]
    B --> C["Class register and marks"]
    B --> D["Live camera scan"]
    B --> E["Academic assistant"]
    D --> F["Identity and liveness checks"]
    F --> G["Faculty review"]
    G --> C
    C --> H[("SQLite or configured MongoDB")]
    H -->|Authorized records| E
```

*Figure 1. A successful camera check reaches the register through faculty review. The assistant has read-only access to permitted records.*

### Data model and consistency

| Record | Unique identifier | Contents |
| --- | --- | --- |
| Account | Username, faculty ID or roll number | Role-specific profile, password hash and session token |
| Student portrait | Student roll number | Optional JPEG and numerical face representation in the student profile |
| Attendance | Roll number, subject and date | Present or absent |
| Marks | Roll number and subject | Two internal scores and one external score |
| Activity | Event ID | Time, staff account, action and summary |

SQLite stores these records locally in `backend/instance/portal.sqlite3`. A MongoDB replica set can provide transactional storage when explicitly configured. The reported tests used SQLite. The external MongoDB deployment remains unverified.

When a staff member loads a register, the server calculates a version from the roster and saved entries. The dashboard sends that version back on save. If another user has changed the register, the server asks the editor to reload. It also rejects repeated roll numbers and students outside the selected section. If any entry fails validation, the transaction rolls back the batch.

## 4. Multi-face attendance and anti-spoofing

### Enrollment and identity matching

An administrator uploads or captures a portrait with permission. The portal accepts a portrait only when it detects one face. It aligns the face and converts it into a numerical representation called an embedding. The profile stores the portrait and embedding together. Removing the portrait clears both.

During a live scan, [OpenCV YuNet](https://github.com/opencv/opencv_zoo/tree/main/models/face_detection_yunet) locates faces and facial landmarks. [SFace](https://github.com/opencv/opencv_zoo/tree/main/models/face_recognition_sface) compares each aligned face with enrolled students in the selected class. The implementation processes up to 32 detections per frame. This is a software limit. The project has yet to establish a reliable group size or frame rate on classroom hardware.

### Liveness checks

A student must pass both an image-based check and a movement challenge. [Anti-Spoof-MN3](https://github.com/openvinotoolkit/open_model_zoo/tree/master/models/public/anti-spoof-mn3) is a pretrained MobileNetV3 classifier trained on CelebA-Spoof. The portal evaluates a 128 × 128 RGB face crop and then tracks how the nose moves relative to the eyes. The program assigns each recognized student a random turn direction and asks them to face forward again.

| Check | Current setting | Action on failure |
| --- | --- | --- |
| Face crop | At least 80 pixels on each side, fully in frame | Ask the student to move closer or reposition. |
| Identity | Cosine similarity of at least 0.45 and a lead of at least 0.06 over the next candidate, when present | Leave the identity unresolved. |
| Image liveness | Live score of at least 0.65 | Clear the current challenge and request another attempt. |
| Head movement | Center, turn in the assigned direction and return within 20 seconds | Restart after timeout or a tracking gap over four seconds. |
| Duplicate identity | One occurrence per frame and one successful check per session | Reject simultaneous duplicates and suppress repeated entries. |

These values are implementation settings. A score of 0.65 does not establish a 65% probability of genuine attendance. The system needs local calibration before staff can judge the error rates.

### Faculty review

A successful check fills an unmarked row in the browser. If a student already has an absence, the system asks faculty to review the conflict. An uploaded group photograph can suggest identities but cannot mark anyone present. Faculty can correct any row and must select **Save attendance** to commit changes. A failed check alone should never determine an absence.

## 5. AI academic assistant

The assistant handles six question types covering attendance history, attendance targets, marks, grade targets, study plans and profile details. It trains a small classifier locally on **94 synthetic example phrases** in `backend/intents.py`. The vision models use pretrained weights. Enrolling a student does not retrain those models.

The classifier assigns weights to words, adjacent word pairs and three-character sequences using term frequency–inverse document frequency (TF-IDF). Ridge regression learns how those features relate to the six question types. Additional rules interpret subject codes, percentages, time ranges and follow-up questions. If the system cannot classify a request reliably, it offers examples of supported questions.

The server selects records using the signed-in account. Students can query their own records. Staff choose a year and branch for class-level questions. The model selects the kind of question, and read-only functions compute the answer. No external AI service or paid API key is required.

### Worked example from the demonstration account

**“What if I miss three more ML classes?”** The demo student has attended six of eight classes, or 75%. Three further absences leave six attendances across eleven classes. The resulting rate is **54.5%**. The tested prompt used the numeral 3.

**“How many consecutive classes would raise my attendance from 75% to 90%?”** Starting at six of eight, attending eleven more gives 17 out of 19, or 89.5%. Attending twelve gives 18 out of 20. The smallest number that reaches the target is **12 classes**.

**“What external mark do I need for 85% in ML?”** Two internal assessments contribute up to 20 marks each, and the external assessment contributes up to 100. The target is 85% of 140, or 119 marks. With 37 internal marks, the required external score is **82 out of 100**. A missing internal score leaves the calculation pending. A recorded zero counts toward the total.

For revision planning, the assistant prioritizes subjects with lower completed marks and suggests daily 45-minute sessions. It supports plans from one to fourteen days. It has no official timetable, assignment deadlines or exam calendar.

## 6. Security and responsible use

The server checks the session and role before returning protected records. It stores password hashes, limits repeated sign-in attempts and invalidates earlier account sessions after a password change. Students cannot substitute another roll number to retrieve a classmate’s marks or attendance through the assistant.

The camera processes live frames in memory. Enrolled portraits, embeddings, attendance and marks persist in storage. The institution should obtain permission before enrollment, offer equivalent manual attendance, restrict access to database backups and exports, and define when to remove biometric records. Deleting a student account also removes the associated attendance and marks, so staff should review record-retention requirements before deletion.

Faculty currently have access across sections. Before campus deployment, restrict that access to assigned classes, rotate the previously exposed cloud credential, enable HTTPS, configure a stable signing secret and test backup restoration. The in-memory scan sessions require a single application process or routing that keeps a session on the same process.

## 7. Testing and results

The verification run on 18 December 2026 used a temporary SQLite database, the supplied reference portraits, fictional academic records and a simulated Chrome camera. **All 14 automated tests passed.** The browser workflow passed separately.

| Test area | Cases passed | Evidence |
| --- | ---: | --- |
| Accounts and academic records | 7 of 7 | Access restrictions, account changes, rollback, stale edits, persistent marks, imports and duplicate handling |
| Face checks | 3 of 3 | Three still portraits in one frame, independent movement sequences, duplicate and timeout handling |
| Live API and assistant | 4 of 4 | Scan ownership, repeated frame requests, student privacy, class queries and calculation boundaries |

**Camera evidence.** The test combined three supplied portraits into one image. The matcher identified all three, and the liveness check accepted zero as live. The same portraits supplied the enrollment references. This verifies the behavior of that test image and cannot establish recognition accuracy on new people or unseen photographs.

**Browser evidence.** Chrome exercised administrator setup, student and faculty account creation, camera release, register correction, mark entry, CSV download and student access at phone width. The test supplied a simulated successful two-person camera response to check how matches entered the register. Separate tests used simulated head positions to check the movement sequence.

**Assistant evidence.** A supplementary check used 18 manually written questions, three for each supported question type. The application selected the intended category for all 18. A separate answer check showed why classification alone is insufficient. “Build a four day revision schedule” returned the default seven days, while “Build a 4 day revision schedule” returned four days. Using digits is a practical workaround until the parser supports written numbers.

## 8. Limitations and future work

The next step is a supervised pilot with consenting volunteers. Keep an independent manual register for comparison. Test different cameras, classroom distances, lighting conditions, group sizes, printed portraits and screen replays. Record how often the system accepts an incorrect identity, rejects a genuine student or accepts a spoof. Measure the time from opening the camera to saving a reviewed register.

Prioritize three improvements after the pilot.

1. **Calibrate camera settings.** Use separate enrollment and evaluation images and test on volunteers who did not contribute to threshold selection. Publish the number of attempts alongside each error rate.
2. **Support multiple periods.** Add a class-session identifier to each attendance record so repeated lectures on the same day remain distinct.
3. **Improve assistant evaluation.** Add written-number parsing and test complete answers against independently calculated results, including missing marks, empty classes and follow-up questions.

## 9. Conclusion

Campus360 connects the evidence used to take attendance with the records students later consult. Its central design choice is that a camera match proposes an entry and a staff member decides what to save. The tests support a local demonstration of that workflow and the academic calculations. A supervised classroom pilot is the next step before using camera decisions for official attendance.

## Appendix. Reproducing the demonstration

1. On Windows, launch `Try Demo.cmd`. Choose a role and select **Explore as**. The demonstration uses temporary data and discards changes on shutdown.
2. As a student, ask “What if I miss 3 ML classes?” and “What external mark do I need for 85% in ML?” Compare the answers with the worked examples in Section 5.
3. As faculty, open **Attendance** for third-year CSBS. Choose **Live attendance** to preview the camera. For a supervised match, first enroll a consenting volunteer’s portrait through the administrator dashboard. Review the register before saving.
4. To use the permanent local installation, launch `Start Portal.cmd` and create the first administrator. The project README lists installation, configuration and backup instructions.

### Implementation and test references

- `backend/app.py`, `backend/accounts.py` and `backend/storage.py` implement access control, validation and persistence.
- `backend/vision.py`, `backend/live.py` and `frontend/js/live.js` implement identity matching, liveness challenges and the camera interface.
- `backend/academics.py`, `backend/intents.py` and `backend/assistant.py` implement the register, gradebook and assistant.
- `tests/test_portal.py`, `tests/test_live_and_assistant.py` and `tests/browser.py` contain the repeatable checks. The 18-question spot check was separate from the automated suite.

Run the following commands from the project root after installing the dependencies in the README.

```powershell
.\.portal-venv\Scripts\python.exe -m unittest discover -s tests -t . -v
.\.portal-venv\Scripts\python.exe -m tests.browser
```
