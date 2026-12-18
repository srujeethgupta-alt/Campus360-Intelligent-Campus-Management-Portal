# Campus360 – Intelligent Campus Management Portal

**Complete project audit and evaluation · 18 December 2026**  
**Decision — NEEDS SIGNIFICANT IMPROVEMENT · 57/100 · No production rollout**

## 1. Executive summary

Campus360 can demonstrate a small college class register on one computer. A fictional administrator created accounts, a lecturer saved attendance and marks, and a student saw the results on a phone-sized screen. The same tests exposed three risks to official records.

1. **Access is too broad.** An instructor from a different department could read a student's fee balance and write attendance for an unrelated class. No teaching assignment limits these operations.
2. **Academic history is unstable.** Two saves for the same student, subject and date retained only the last status. A branch transfer moved the earlier absence into the destination class report. Deleting an account can erase its associated academic records.
3. **Eligibility can be wrong.** A student with 377 attendances out of 503 still needs one class to reach 75%. Rounding before filtering removed that student from the shortage list. An unmarked student also has no entry in the denominator.

Keep the manual register, gradebook, student self-service, supervised camera review and focused academic assistant. **Use fictional data only for demonstrations.** Require scoped access, immutable academic history, verified recovery and privacy controls before a real pilot. Keep face processing optional and disabled for real participants until a separate validation and governance decision.

The inventory contains **105 evaluated capabilities**, including 80 existing or partially present items and 25 gaps. Of these, 23 passed the bounded verification described here. Four produced incorrect outcomes. The proposed changes require approval. This audit changed display branding and documentation only.

## 2. Project overview

**Purpose.** College staff manage student and faculty accounts, take attendance, enter marks and inspect reports. Students see their own records and can ask structured academic questions. A temporary sample installation and offline face utilities accompany the portal. The intended deployment evaluated here is a single college with multiple programs, terms, teaching assignments and parallel classes.

**Scope and provenance.** Reviewed the workspace rooted at `G:\idp`, including hidden entries, first-party application and test source, two Markdown documents, templates, scripts, styles, image references, notebook structure and code, model files, dependency manifests and launchers. Inspected private data locations by metadata only. Did not import, train on, open as test images or enumerate student identities from supplied files. Third-party code, runtime copies and generated files were inventoried as dependencies or artifacts, without a line-by-line supplier audit. Git returned “not a git repository” for both status and root discovery. No nested repository was located. A clean working tree, authorship history and earlier local changes cannot be established. Section 22 records the targeted edits.

| Location | Observed content and operational significance |
|---|---|
| `frontend/` | Six Jinja HTML files, six JavaScript modules, one stylesheet and local `images/mark.svg` and `images/campus.svg`. Shared pages use both graphics. |
| `backend/` | Flask, accounts, storage adapters, academic operations, vision, live sessions, assistant and CLI tools. Local instance data belongs outside a release. |
| `model/` | Three active ONNX weights with license files, offline scripts, an attendance CSV, an older H5 experiment and a bundled shell tree. |
| `tests/`, `.test-output/` | Two unittest modules and a Playwright script. Prior screenshots, including failure output, cannot establish current behavior. Protect or exclude them. |
| `dataset/`, `backend/dataset/`, `dataset (2).zip`, `idp.ipynb` | Potentially sensitive reference material, archive and experiment outputs. Exclude from releases and ordinary automated tests. |
| Root and runtime copies | Three CMD scripts, `README.md`, `PROJECT_REPORT.md`, `.gitignore`, copied Python source, environments and empty scaffolding. No root application package, CI workflow, container definition or production service configuration found. |

**Documentation cross-check.** The README accurately states the daily key, broad staff visibility, fixed scoring, separate demo and limits of live scans. Its conflict protection assumes clients send a version. Its import fallback creates a subject outside the editable list. Historical test and phrase-routing figures in `PROJECT_REPORT.md` are previous observations. They do not establish current recognition accuracy, classroom throughput or general language understanding. The startup guide points correctly to `backend/requirements.txt`. The root item named `requirements.txt` is a directory.

## 3. Current technology stack

| Layer | Identified implementation | Verification boundary |
|---|---|---|
| Client | HTML, Jinja, CSS, native ES modules, Fetch, dialogs, MediaDevices, Canvas, CSV Blob downloads | Node 24.13.0 syntax checks and Chrome 158.0.8127.108 walkthrough. No Node build manifest or transpilation step. |
| Application | Python 3.14.3, Flask 3.0.0, Werkzeug 3.1.6, signed session cookie | Local threaded Werkzeug server bound to loopback. No production server exercised. |
| Persistence | SQLite 3.50.4 with JSON operations, optional PyMongo 4.17.0 adapter | Temporary SQLite exercised. MongoDB needs a transaction-capable replica set and was left disconnected. |
| Vision | Pillow 12.1.1, NumPy 2.4.4, OpenCV 4.13.0.92, YuNet, SFace and Anti-Spoof-MN3 | Local checksums and non-person input inference. No TensorFlow or dedicated GPU required by the active code. |
| Language | Local TF-IDF features, ridge regression, pattern rules and deterministic Python calculations | Selected questions exercised. No remote LLM or paid runtime API found. |
| Development | PowerShell, CMD, unittest, Playwright 1.66.0 and installed Chrome | Existing environment only. No new installation or package upgrade. |

`backend/requirements.txt:1–5` uses ranges for Flask, Pillow, NumPy, opencv-python and PyMongo. Test dependencies are separate in `tests/requirements.txt:1–2`. The active environment inherits system packages. OpenCV base and contrib distributions both expose cv2. Resolve to one tested distribution and lock a clean environment before release. A successful pip dependency check cannot establish reproducibility or vulnerability status.

## 4. Existing system architecture

```text
Browser  →  Jinja shell + dashboard tabs  →  same-origin Flask routes
                                                │
                                  session, role, account token
                                                │
                   ┌─────────────────────┬──────┴──────────────┐
              accounts / register   vision / live scans   academic queries
                   └─────────────────────┴─────────────────────┘
                                                │
                                      request-scoped store
                                     SQLite  or  MongoDB
Offline utilities  →  local files  →  explicit import into existing accounts
```

The application factory in `backend/app.py:76–98,330–356` selects a store, mounts handlers and registers the academic, live and assistant modules. Importing the module also creates a default application, which can initialize a database. The tests in §20 set environment variables before import. The browser loads shared helpers and switches dashboard panels without a frontend router. Server checks run independently of tab visibility.

The normal local configuration uses `PORTAL_DB` or `backend/instance/portal.sqlite3`. `PORTAL_MONGO_URI` selects the legacy database. `PORTAL_SECRET` controls session signing and `PORTAL_HTTPS=1` enables the Secure cookie flag. The latter does not provision TLS. Demo mode uses a separate temporary SQLite store and cookie name, even alongside a normal installation. No environment values or database contents are reproduced.

## 5. Complete feature inventory

Each row represents a separate user outcome, operational control or material gap. Closely related controls share a row when they serve one outcome. Platform weaknesses discussed later are cross-referenced to these capabilities. Optional gaps are distinguished from essential additions. Hypothetical technologies with no implementation or business case are excluded from counts.

**How to read the table**

- College relevance starts with the user. A = college administrator, F = faculty, S = student, H = proposed department head, Ops = operator. All covers the three active roles.
- Evidence runs from source locations to interface, data and optional runtime check. File paths are relative to the workspace. Missing features cite the nearest inspected boundary and use a dash where no implementation exists. UI-only, internal and command-line capabilities have no additional HTTP endpoint. Shared route names are expanded in §15.
- The data field uses A for admins, F for faculty, S for students, U for any account, T for attendance, G for marks and E for activity. Guarded requests also consult the caller's account. RAM denotes transient state.
- The final check field uses **T** for selected automated tests, **P** for the isolated API probe, **B** for Chrome and **L** for the measurement and boundary fixtures in §20. Where absent, evidence comes from inspection. A check tag may cover only the part explained in the issue column.
- **P0** means a critical security or correctness requirement. **P1** means necessary for correct operation, **P2** an important improvement and **P3** optional. Priority on KEEP means the importance of preserving that behavior.

| ID | Module | Feature | Current Status | College Relevance | Issue | Recommended Action | Priority | Justification | Source Evidence |
|---|---|---|---|---|---|---|---|---|---|
| 001 | Access | First local administrator | Fully implemented and verified | A · Bootstrap one owner | Loopback only, also has CLI | KEEP | P1 | Rejecting repeated setup protects ownership | `frontend/index.html:5–34` `frontend/js/main.js:6–32` `backend/app.py:135–148` `backend/database_setup.py:13–20` `tests/test_portal.py:38–49` · POST /setup · A,E · T,B |
| 002 | Access | Role sign-in and optional student branch | Fully implemented and verified | All · Start a session | Branch is a login hint only | KEEP | P1 | Three roles reached the correct dashboard | `frontend/index.html:19–34` `frontend/js/main.js:6–32` `backend/app.py:150–181` · POST /login · U · T,B |
| 003 | Access | Dashboard and student self-only checks | Fully implemented and verified | All · Protect personal records | Staff scopes evaluated separately | KEEP | P0 | Backend denies cross-student reads and writes | `frontend/dashboard.html:8–17` `frontend/js/main.js:55–104` `backend/app.py:37–66` `backend/app.py:197–205` `tests/test_portal.py:50–70` · GET /admin /faculty /student · U · T,B |
| 004 | Access | Password change and administrator reset | Fully implemented and verified | All · Replace compromised credentials | Recovery requires an administrator | KEEP | P1 | Hash and token rotation invalidated previous sessions | `frontend/dashboard.html:40–47` `frontend/js/main.js:34–45` `frontend/js/directory.js:46–67` `backend/app.py:187–195` `backend/app.py:223–250` `backend/accounts.py:43–56` `tests/test_portal.py:139–148` · POST /password or account PUT · U,E · T |
| 005 | Access | Logout and session lifecycle | Partially implemented | All · End shared-device access | Cookie cleared locally, no per-login server revocation | MODIFY | P1 | Allow revocation and enforce a maximum lifetime | `frontend/js/main.js:46–54` `backend/app.py:68–85` `backend/app.py:182–185` · POST /logout · U,cookie · T,B |
| 006 | Access | Sign-in throttling | Implemented but not verified | All · Limit repeated attempts | Per-process address counters reset on success | MODIFY | P1 | Shared campus networks need fair limits and monitoring | `frontend/js/main.js:23–31` `backend/app.py:158–179` · POST /login · RAM |
| 007 | Access | Legacy credential upgrade | Implemented but not verified | Ops · Transition existing accounts | Plaintext fallback until next successful login | MODIFY | P0 | Force a bounded reset and retire fallback after migration | `backend/app.py:163–179` `backend/accounts.py:43–56` · POST /login · U |
| 008 | Access | Request and browser protections | Partially implemented | All · Protect writes and rendering | Origin rejection tested, proxy behavior untested | MODIFY | P1 | Confirm trusted hosts and HTTPS before sharing access | `frontend/js/ui.js:12–18` `backend/app.py:100–129` `tests/test_portal.py:38–49` · all routes · — · T |
| 009 | Access | Faculty teaching scope | Not implemented | F · Restrict reads and writes to allocated classes | All sections accessible across departments | ADD | P0 | Prevent unrelated disclosure and record changes | `frontend/dashboard.html:22–30` `backend/app.py:37–66` `backend/academics.py:66–101` `backend/assistant.py:210–236` · staff routes in §15 · F,S,T,G · P |
| 010 | Access | Department head oversight | Not implemented | H · Review assigned department | Admin or faculty roles only | ADD | P1 | Delegate review without global editing rights | `frontend/dashboard.html:8–17` `backend/accounts.py:8–13` `backend/app.py:197–205` · — · — |
| 011 | Access | Platform super administrator | Not implemented | Ops · Multi-campus operations | No tenancy requirement established | DEFER | P3 | Another unrestricted role adds risk at one college | `backend/accounts.py:8–13` `backend/storage.py:7–12` · — · — |
| 012 | Interface | Shared role dashboards and filters | Fully implemented and verified | All · Navigate authorized tasks | One shell with role tab declarations | KEEP | P1 | Real navigation across all three views succeeded | `frontend/dashboard.html:2–38` `frontend/admin_dashboard.html:1–3` `frontend/faculty_dashboard.html:1–2` `frontend/student_dashboard.html:1–2` `frontend/js/main.js:55–104` `backend/app.py:197–205` · GET /admin /faculty /student · U · B |
| 013 | Interface | Adaptive layout and accessible controls | Partially implemented | All · Use phones and keyboards | Sample widths passed, camera prompts rely on vision | MODIFY | P2 | Provide equivalent prompts and test focus and zoom | `frontend/base.html:4–12` `frontend/css/style.css:100–159` `frontend/js/live.js:9–31` `backend/app.py:130–140` · GET / and assets · — · B |
| 014 | Interface | Loading, error recovery and unsaved-change guards | Implemented but not verified | All · Recover from failed edits | No full browser interruption or race exercise | MODIFY | P2 | Protect class edits when retrying or expiring sessions | `frontend/js/main.js:46–104` `frontend/js/ui.js:8–40` `frontend/js/records.js:109–138` `backend/app.py:117–129` · shared fetch · — |
| 015 | Interface | Print current record | Frontend only | S,F · Take a paper copy | Browser print only, no certified report | DEFER | P3 | Keep informal output separate from official transcripts | `frontend/js/records.js:221–241` `frontend/css/style.css:100–137` · local · current view |
| 016 | People | Student creation and roll uniqueness | Fully implemented and verified | A · Enrol individual accounts | Single institutional roll used as login | KEEP | P1 | Normalized IDs and duplicate checks protect registration | `frontend/admin_dashboard.html:7–30` `frontend/js/directory.js:14–67` `backend/app.py:223–250` `backend/accounts.py:64–87` `tests/test_portal.py:139–148` · POST /admin/students · S,E · T,B |
| 017 | People | Student profile and contact updates | Partially implemented | A,S,F · Maintain student identity | Faculty response includes contact and fee fields | MODIFY | P0 | Return allowed fields by purpose and scope | `frontend/js/directory.js:46–67` `frontend/js/records.js:165–181` `backend/app.py:215–250` `backend/app.py:267–270` `backend/accounts.py:89–90` · GET /student/data/{roll} and GET,PUT /admin/students/{id} · S,E · P,B |
| 018 | People | Class placement and transfer | Broken implementation | A · Move students while retaining history | Prior absence appeared in destination roster | MODIFY | P0 | Date memberships so historical reports remain accurate | `frontend/js/directory.js:46–67` `backend/app.py:223–250` `backend/academics.py:148–157` · PUT /admin/students/{id} and section report · S,T · P |
| 019 | People | Registration number and student lifecycle | Not implemented | A · Admit, suspend, graduate and reactivate | No independent registration ID or status | ADD | P1 | Preserve identity through roll changes and completion | `frontend/admin_dashboard.html:7–29` `backend/accounts.py:64–87` `backend/storage.py:7–12` · — · — |
| 020 | People | Student deletion | Partially implemented | A · Close an account | Deletes marks, attendance and portrait with account | MODIFY | P0 | Deactivate first and separate approved erasure from archival | `frontend/js/directory.js:79–86` `backend/app.py:237–249` `tests/test_portal.py:98–115` · DELETE /admin/students/{id} · S,T,G,E · T,P |
| 021 | People | Student search and filters | Fully implemented and verified | A · Find a roster member | Browser text search and API branch filter sampled | KEEP | P2 | Supports targeted work on a small roster | `frontend/dashboard.html:30–36` `frontend/js/directory.js:68–110` `backend/app.py:206–214` · GET /admin/students · S · P,B |
| 022 | People | Bulk student registration | Not implemented | A · Admit a cohort | Importer requires existing accounts | ADD | P1 | Preview duplicates and reject invalid placement before commit | `frontend/js/directory.js:68–78` `backend/import_datasets.py:20–59` · — · — |
| 023 | People | CGPA entry and display | Partially implemented | A,S · Track a supplied result | Manual 0–10 value lacks period and provenance | MODIFY | P2 | Label external results and show their effective term | `frontend/js/directory.js:14–67` `frontend/js/records.js:221–241` `backend/accounts.py:76–87` `backend/assistant.py:229–242` · student CRUD and /assistant · S · T,B |
| 024 | People | Fee balance and outstanding total | Partially implemented | A,S · Show an informational balance | No ledger, reconciliation or restricted finance view | MODIFY | P1 | Limit to approved readers and label source or hide | `frontend/js/directory.js:88–105` `frontend/js/records.js:165–181` `backend/accounts.py:76–87` `backend/app.py:267–270` · student CRUD and profile · S · P |
| 025 | People | Faculty creation, edit and duplicate control | Fully implemented and verified | A · Maintain teaching accounts | Department is descriptive only | KEEP | P1 | Create, edit, read and duplicate rejection succeeded | `frontend/admin_dashboard.html:7–30` `frontend/js/directory.js:46–78` `backend/app.py:206–250` `backend/accounts.py:64–79` · GET,POST /admin/faculty and GET,PUT /admin/faculty/{id} · F,E · P,B |
| 026 | People | Faculty self profile | Fully implemented and verified | F · Check personal details | Separate personal route | KEEP | P2 | Own account retrieved on dashboard and API | `frontend/js/records.js:165–181` `frontend/js/records.js:221–227` `backend/app.py:257–265` · GET /faculty/data/{id} · F · P,B |
| 027 | People | Faculty departure | Partially implemented | A · Remove access | Delete revokes login but loses staff profile | MODIFY | P1 | Archive the responsible teacher for historical review | `frontend/js/directory.js:79–86` `backend/app.py:237–249` · DELETE /admin/faculty/{id} · F,E · P |
| 028 | People | Faculty directory search | Implemented but not verified | A · Locate staff by ID or contact | Shared filter, faculty search unexercised | MODIFY | P2 | Page large lists and keep filters after changes | `frontend/js/directory.js:68–110` `backend/app.py:206–214` · GET /admin/faculty · F |
| 029 | People | Directory CSV export | Fully implemented and verified | A · Export selected people | Download verified on fictional rows only | KEEP | P2 | Filtered student and faculty exports supported reconciliation | `frontend/js/directory.js:68–105` `frontend/js/ui.js:71–84` `backend/app.py:206–214` · directory GET then local CSV · S,F · B |
| 030 | Institution | College and university profile | Not implemented | A · Define institution, affiliation and local policy | No institution entity | ADD | P1 | Set reporting identity and campus timezone once | `backend/accounts.py:8–14` `backend/storage.py:7–12` · — · — |
| 031 | Institution | Department management | Partially implemented | A · Group people by department | Free text cannot govern roles or hierarchy | MODIFY | P1 | Create stable department IDs and validate assignments | `frontend/admin_dashboard.html:7–26` `frontend/js/directory.js:14–67` `backend/accounts.py:64–80` · account CRUD · S,F |
| 032 | Institution | Program and branch catalogue | Partially implemented | A · Define courses of study | Five fixed branches, no program or curriculum links | MODIFY | P1 | Map programs to the correct department and intake | `frontend/dashboard.html:2–5` `backend/accounts.py:8–14` `backend/accounts.py:30–41` · account CRUD · S,constants |
| 033 | Institution | Academic years and semesters | Not implemented | A · Separate offerings across terms | Year of study cannot identify a cohort or term | ADD | P1 | Preserve repeat courses and cross-year results | `frontend/dashboard.html:2–5` `backend/accounts.py:8–14` `backend/storage.py:7–12` · — · — |
| 034 | Institution | Section management | Partially implemented | A,F · Group class rosters | Year plus branch cannot distinguish parallel sections | MODIFY | P1 | Give each cohort and section independent membership | `frontend/dashboard.html:2–5` `backend/accounts.py:30–41` `backend/academics.py:31–48` · GET /register · S |
| 035 | Institution | Subject catalogue | Partially implemented | A,F · Define taught subjects | Four global constants offered to everyone | MODIFY | P1 | Version course codes and associate them with programs | `frontend/dashboard.html:22–29` `backend/accounts.py:8–14` `backend/app.py:281–284` `backend/academics.py:22–28` · GET /subjects · constants · P |
| 036 | Institution | Faculty, subject and class allocation | Not implemented | A,H · Assign teaching responsibility | No teaching assignment record | ADD | P0 | Authorization must follow actual teaching dates | `frontend/dashboard.html:22–29` `backend/storage.py:7–12` `backend/academics.py:66–100` · — · — |
| 037 | Institution | Academic calendar | Not implemented | A · Define teaching days and closures | Any past ISO date allowed | ADD | P1 | Exclude holidays and cancelled teaching from obligations | `frontend/dashboard.html:22–29` `backend/academics.py:13–21` · — · — |
| 038 | Institution | Class timetable and scheduled class selector | Not implemented | A,F · Plan and open a period | No timetable, substitution or scheduled instance | ADD | P1 | Start the right class and prevent overlaps | `frontend/dashboard.html:22–29` `backend/academics.py:71–101` · — · — |
| 039 | Institution | Classroom and capacity management | Not implemented | A · Allocate rooms | No room register | DEFER | P3 | A room label on the timetable suffices initially | `frontend/dashboard.html:22–29` `backend/storage.py:7–12` · — · — |
| 040 | Attendance | Class roster and saved register | Fully implemented and verified | A,F · Reopen subject and date | Limited to current year and branch | KEEP | P1 | Restores prior rows and a version for review | `frontend/dashboard.html:22–29` `frontend/js/records.js:11–34` `backend/academics.py:31–48` `backend/academics.py:71–75` · GET /register · S,T,G · T,B |
| 041 | Attendance | Separate roster listing | Duplicate implementation | A,F · Fetch only names and rolls | No current UI caller, duplicates register roster | MERGE | P2 | Share one scoped roster query with a compatibility view | `backend/academics.py:31–48` `backend/academics.py:66–69` · GET /students/{year}/{branch} · S |
| 042 | Attendance | Manual attendance and fallback | Fully implemented and verified | A,F · Record Present or Absent without camera | Two statuses under current policy | KEEP | P0 | Saved reviewed entries reached students without portraits | `frontend/js/records.js:35–65` `frontend/js/records.js:112–140` `backend/academics.py:77–126` · POST /attendance/manual · S,T,E · T,B |
| 043 | Attendance | Bulk marking and reset | Partially implemented | A,F · Accelerate register entry | All present tested, mass absence may include unresolved scans | MODIFY | P1 | Preview the count and confirm explicit exceptions | `frontend/js/records.js:88–119` `backend/academics.py:77–126` · local then POST /attendance/manual · T · B |
| 044 | Attendance | Unmarked and partial saves | Partially implemented | A,F · Save only resolved rows | Unmarked students vanish from their denominator | MODIFY | P0 | Use draft, reconciliation and finalization stages | `frontend/js/records.js:119–138` `backend/academics.py:77–126` `backend/academics.py:50–63` · POST /attendance/manual · S,T · P |
| 045 | Attendance | Subject and calendar date validation | Fully implemented and verified | A,F · Reject invalid classes | Limited to configured subjects and past or current dates | KEEP | P1 | Invalid subject and future-date cases rejected | `frontend/dashboard.html:22–29` `backend/academics.py:13–28` `backend/academics.py:77–101` `tests/test_portal.py:71–97` · GET /register and POST /attendance/manual · T · T |
| 046 | Attendance | Repeated periods and duplicate prevention | Broken implementation | A,F · Count each taught period exactly once | Daily upsert loses a second same-subject period | MODIFY | P0 | Key by session and enrolment, preserve retry safety | `frontend/js/records.js:119–138` `backend/academics.py:86–108` `backend/storage.py:7–12` `backend/storage.py:68–75` · POST /attendance/manual · T · T,P |
| 047 | Attendance | Batch rollback and conflict detection | Partially implemented | A,F · Avoid simultaneous overwrites | Stale version rejected only when supplied | MODIFY | P0 | Require a version on every update and retest parallel writers | `frontend/js/records.js:119–138` `backend/academics.py:94–126` `backend/storage.py:28–37` · attendance and marks POST · T,G · T |
| 048 | Attendance | Manual correction and accountability | Partially implemented | A,F · Repair incorrect marks of presence | Overwrites lack previous value, reason and reviewer | MODIFY | P0 | Keep append-only revisions and lock finalized sessions | `frontend/js/records.js:35–65` `backend/academics.py:101–126` `backend/accounts.py:17–20` · POST /attendance/manual · T,E · T,P |
| 049 | Attendance | Disputes and controlled approval | Not implemented | S,F,H · Resolve contested or late changes | No request state or separation of duties | ADD | P1 | Require review after lock without delaying normal drafts | `frontend/dashboard.html:8–17` `backend/storage.py:7–12` · — · — |
| 050 | Attendance | Percentage and classes needed | Fully implemented and verified | S · Understand recorded attendance | Verified only for equal weight and 75% | KEEP | P1 | Correct integer recovery math and zero handling | `frontend/js/records.js:182–193` `backend/academics.py:50–63` `backend/academics.py:134–139` `tests/test_portal.py:149–156` · GET /attendance/student/{roll} · S,T · T,P,B |
| 051 | Attendance | Term and attendance policy | Not implemented | A,H · Define eligibility rules | No weights, exemptions, make-up or effective dates | ADD | P1 | Compute decisions from approved policy and eligible sessions | `backend/academics.py:50–63` `backend/storage.py:7–12` · — · — |
| 052 | Attendance | History and subject selector | Partially implemented | S,A,F · Inspect dates and decisions | History verified, subject switch untested and no term | MODIFY | P1 | Show session identity and authorized corrections per term | `frontend/js/records.js:194–204` `backend/academics.py:140–147` · GET /attendance/history/{roll} · S,T · T,B |
| 053 | Reports | Class report and student detail | Partially implemented | A,F · Review attendance and results | Current membership joins every historic date | MODIFY | P0 | Use historical enrolment and field-limited projections | `frontend/js/records.js:142–181` `frontend/js/records.js:216–220` `backend/academics.py:148–157` `backend/app.py:267–270` · section and detail GETs in §15 · S,T,G · P,B |
| 054 | Reports | Below-75% filter and export selection | Broken implementation | A,F · Find shortages | Rounded 75.0% hides 377 of 503 | MODIFY | P0 | Use one integer policy decision for screen, CSV and assistant | `frontend/js/records.js:7–9` `frontend/js/records.js:142–164` `backend/academics.py:50–63` `backend/academics.py:148–157` · GET /attendance/section/{year}/{branch} · S,T · L,B |
| 055 | Reports | Class, grade and history CSV | Partially implemented | A,F,S · Share or retain selected records | Some exports include unsaved edits and omit class date | MODIFY | P1 | Label drafts, include scope, log authorized downloads | `frontend/js/ui.js:71–84` `frontend/js/records.js:19–26` `frontend/js/records.js:142–164` `frontend/js/records.js:194–215` `backend/academics.py:71–75` · local after corresponding GET · S,T,G · B |
| 056 | Reports | Administrative activity stream | Partially implemented | A · Inspect recent operations | 100 events returned, sparse details, no protected trail | MODIFY | P1 | Record role, durable actor ID, reason and affected revision | `frontend/js/directory.js:112–116` `backend/app.py:252–255` `backend/accounts.py:17–20` · GET /admin/activity · E · T,P,B |
| 057 | Reports | Department and administration summaries | Not implemented | H,A · Monitor classes, completion and exceptions | Only per-section and activity views | ADD | P1 | Identify missing registers before issuing shortage lists | `frontend/admin_dashboard.html:1–3` `backend/academics.py:148–157` `backend/storage.py:7–12` · — · — |
| 058 | Vision | Portrait upload, replace, capture and clear | Partially implemented | A · Enrol one consenting student | Invalid and blank rejected, positive enrolment untested | MODIFY | P0 | Validate consent, uniqueness, capture quality and deletion | `frontend/js/directory.js:14–67` `frontend/js/ui.js:85–131` `backend/accounts.py:82–87` `backend/vision.py:82–92` · student POST or PUT · S · P |
| 059 | Vision | Image validation and face detection | Partially implemented | A,F · Decode images and locate faces | Blank case passed, group recall unknown | MODIFY | P1 | Return guidance for glare, occlusion and truncation | `frontend/js/ui.js:85–94` `backend/vision.py:14–26` `backend/vision.py:48–76` `backend/app.py:76–85` · enrolment and scan POST · ONNX · P,B |
| 060 | Vision | Aligned recognition and ambiguity rejection | Partially implemented | A,F · Match only enrolled classmates | Vector inference ran, no labelled identity pairs | MODIFY | P0 | Calibrate similarity and margin against false matches | `frontend/js/records.js:66–106` `backend/app.py:286–307` `backend/vision.py:94–123` · POST /faculty/attendance/face and live frame · S,ONNX · P |
| 061 | Vision | Class photo reference and unknown handling | Partially implemented | A,F · Review multiple possible names | No enrolled references rejected, positive match UI untested | MODIFY | P1 | Keep reference-only and expose unresolved counts without absence | `frontend/js/records.js:66–90` `backend/app.py:286–307` `backend/vision.py:94–123` · POST /faculty/attendance/face · S · P |
| 062 | Vision | Legacy scan path and multipart input | Duplicate implementation | A,F · Support earlier clients | Second decorator and transport for same scan | MERGE | P2 | Keep alias until consumer review, centralize validation | `frontend/js/records.js:66–81` `backend/app.py:286–307` · POST /faculty/attendance · S |
| 063 | Vision | Student portrait delivery | Implemented but not verified | S,A,F · Show a profile image | Any faculty member can request any stored portrait by design | MODIFY | P0 | Default to initials and authorize each permitted purpose | `frontend/js/records.js:165–181` `backend/app.py:59–66` `backend/app.py:272–280` · GET /student/photo/{roll} · S |
| 064 | Vision | Legacy image URL | Duplicate implementation | S,A,F · Serve older image references | Branch argument ignored by same handler | MERGE | P1 | Migrate callers to a single authorized image resource | `backend/app.py:272–280` · GET /student/image/{roll}/{branch} · S |
| 065 | Vision | Live camera start, preview and release | Fully implemented and verified | A,F · Open and end a scan | Test covers fake video with zero faces | KEEP | P1 | Review stopped video and left blanks unchanged | `frontend/js/live.js:32–128` `frontend/js/records.js:91–106` `backend/live.py:89–128` · POST /attendance/live/{start,frame,stop} · S,RAM · B,P |
| 066 | Vision | Live scan ownership, order and stop | Fully implemented and verified | A,F · Isolate one capture session | Only a single process tested | KEEP | P1 | Different login, duplicate frame and closed scan refused | `frontend/js/live.js:84–128` `backend/live.py:89–128` `tests/test_live_and_assistant.py:85–103` · live POST · RAM · T |
| 067 | Vision | Multi-face tracking and suggestions | Partially implemented | A,F · Collect multiple candidates once | Mocked simultaneous identities only, no classroom evidence | MODIFY | P0 | Test crowding and manual conflict resolution before reliance | `frontend/js/live.js:9–83` `frontend/js/records.js:91–106` `backend/live.py:34–79` `tests/test_live_and_assistant.py:26–51` · live frame POST · S,RAM · T |
| 068 | Vision | Passive anti-spoof scoring | Partially implemented | A,F · Reject suspicious captures | Blank crop gave finite output, live discrimination unknown | MODIFY | P0 | Measure genuine rejection and presentation errors by camera | `frontend/js/live.js:9–31` `backend/vision.py:29–45` `backend/live.py:44–53` · live frame POST · ONNX · P |
| 069 | Vision | Random turn and return challenge | Partially implemented | A,F · Ask each identity to demonstrate motion | Synthetic transitions only, some users cannot turn | MODIFY | P0 | Validate supervised checks and retain equivalent manual access | `frontend/js/live.js:9–83` `backend/live.py:16–79` `tests/test_live_and_assistant.py:26–51` · live frame POST · RAM · T |
| 070 | Vision | Review before final save | Partially implemented | A,F · Resolve matches and prior absences | No durable source or scan-to-class link on save | MODIFY | P1 | Record staff confirmation and source without retaining video | `frontend/js/records.js:91–138` `backend/live.py:89–128` `backend/academics.py:101–126` · live then manual POST · RAM,T,E · T,B |
| 071 | Vision | Encrypted biometric lifecycle | Not implemented | A,Ops,S · Govern optional biometric use | No consent register, expiry or storage separation | ADD | P0 | Minimize access, honor withdrawal and document erasure | `backend/accounts.py:76–87` `backend/vision.py:82–92` `backend/storage.py:14–26` · — · — |
| 072 | Vision | Embedding rebuild and coverage counts | Backend only | A · Maintain enrolled references | Empty paths tested, bulk write holds transaction | MODIFY | P2 | Restrict maintenance and batch with failure summaries | `backend/app.py:308–329` `backend/vision.py:82–92` · POST /reload_faces and GET /debug/face · S · P |
| 073 | Vision | Model restoration and integrity checks | Partially implemented | Ops · Maintain local ONNX files | Hashes matched, network restore untested | MODIFY | P2 | Check all weights before enabling optional capture | `backend/fetch_models.py:6–42` `backend/vision.py:29–57` · CLI · model files · P |
| 074 | Academics | Internal and external marks entry | Fully implemented and verified | A,F · Score 20, 20 and 100 | Fixed scheme only | KEEP | P1 | Zero, pending, range checks, rollback and persistence passed | `frontend/js/records.js:35–65` `frontend/js/records.js:112–138` `backend/academics.py:77–126` `tests/test_portal.py:98–115` · POST /marks/section · S,G,E · T,B |
| 075 | Academics | Single marks endpoint | Duplicate implementation | A,F · Write one row | Already handled as one-element batch | MERGE | P2 | Preserve clients while enforcing one validation contract | `backend/academics.py:77–126` `tests/test_portal.py:98–115` · POST /marks · S,G,E · T |
| 076 | Academics | Student overview and subject results | Fully implemented and verified | S · View totals and pending work | Current scheme, informal view | KEEP | P1 | Student saw saved attendance and a real zero score | `frontend/student_dashboard.html:1–2` `frontend/js/records.js:205–241` `backend/app.py:267–270` `backend/academics.py:128–139` · GET /marks/{roll}, profile and summary · S,T,G · T,B |
| 077 | Academics | Formal term progress and result publishing | Not implemented | A,F,S · Issue approved results | No term snapshot, release or appeal state | ADD | P1 | Prevent draft marks becoming official without authorization | `frontend/js/records.js:205–241` `backend/academics.py:77–134` `backend/storage.py:7–12` · — · — |
| 078 | Academics | Assessment scheme and exam records | Not implemented | A,F · Define components and retakes | One marks tuple per subject, no examination instance | ADD | P1 | Retain different attempts and reconcile official calculations | `backend/academics.py:10–12` `backend/storage.py:7–12` · — · — |
| 079 | Academics | Exam logistics and seating | Not implemented | A · Schedule examination halls | No exam operations module | DEFER | P3 | Separate operations project after term records stabilize | `frontend/admin_dashboard.html:1–3` `backend/storage.py:7–12` · — · — |
| 080 | Academics | Assignments and submissions | Not implemented | F,S · Collect coursework | No due dates or submission storage | DEFER | P3 | Reuse an existing LMS where available | `backend/assistant.py:219–230` `backend/storage.py:7–12` · — · — |
| 081 | Communication | Class and academic announcements | Not implemented | A,H,F · Share changes with a cohort | No publication or expiry workflow | ADD | P2 | Provide targeted notices for timetable and result changes | `frontend/dashboard.html:8–17` `backend/storage.py:7–12` · — · — |
| 082 | Communication | Shortage notifications and inbox | Not implemented | S,F,H · Warn affected users privately | On-screen filter only, no delivery record | ADD | P1 | Notify only after verification, with remedy and deduplication | `frontend/js/records.js:142–164` `backend/storage.py:7–12` · — · — |
| 083 | Communication | Leave applications and approvals | Not implemented | S,H · Authorize absence exceptions | No leave workflow | DEFER | P2 | Start with policy exceptions, expand only if college owns leave | `backend/storage.py:7–12` `backend/academics.py:101–109` · — · — |
| 084 | Assistant | Academic intent routing | Partially implemented | All · Select a supported calculation | Local examples and keyword rules, no held-out quality study | MODIFY | P2 | Measure routing and decline unclear requests safely | `frontend/js/assistant.js:1–76` `backend/assistant.py:18–42` `backend/intents.py:9–99` · POST /assistant · RAM · T |
| 085 | Assistant | Student attendance forecasts and targets | Fully implemented and verified | S · Calculate attend, miss and target scenarios | Assumes equal classes and valid history | KEEP | P2 | Known fractions and target counts passed | `frontend/js/assistant.js:1–76` `backend/assistant.py:67–106` `tests/test_live_and_assistant.py:104–138` · POST /assistant · T · T,B |
| 086 | Assistant | Recent attendance and absence windows | Implemented but not verified | S,F,A · Review a limited date range | Date boundary coverage incomplete | MODIFY | P2 | Name the reporting period and test boundary dates | `frontend/js/assistant.js:1–76` `backend/assistant.py:43–59` `backend/assistant.py:88–106` `backend/assistant.py:191–208` · POST /assistant · T |
| 087 | Assistant | Marks and external target follow-up | Fully implemented and verified | S · Estimate required marks and switch subjects | Current scheme only | KEEP | P2 | 85% goal and two subject results matched fixtures | `frontend/js/assistant.js:21–76` `backend/assistant.py:113–138` `backend/assistant.py:210–246` `tests/test_live_and_assistant.py:104–138` · POST /assistant · G · T |
| 088 | Assistant | Personal profile answers and account binding | Fully implemented and verified | S · Read own academic snapshot | CGPA is supplied by staff | KEEP | P1 | Identity override refused and own result returned | `frontend/js/assistant.js:21–76` `backend/assistant.py:210–246` `tests/test_live_and_assistant.py:104–138` · POST /assistant · S · T |
| 089 | Assistant | Class totals, pending marks and risk lists | Partially implemented | A,F · Identify students needing support | Unscoped staff access and capped name lists | MODIFY | P0 | Authorize assigned sections and link to complete exact reports | `frontend/js/assistant.js:1–76` `backend/assistant.py:160–208` `backend/assistant.py:210–236` · POST /assistant · S,T,G · T,B |
| 090 | Assistant | Revision plan duration | Broken implementation | S,F,A · Request a study schedule | Four in words silently produces seven days | MODIFY | P2 | Confirm ambiguous durations and disclose preset tasks | `frontend/js/assistant.js:21–76` `backend/assistant.py:141–158` `backend/assistant.py:210–246` · POST /assistant · G · P,T |
| 091 | Assistant | Temporary chat, clearing and unsupported topics | Fully implemented and verified | All · Reset context and ask supported questions | No persistent conversation history | KEEP | P2 | Clear action and unsupported assignment fallback succeeded | `frontend/js/assistant.js:1–76` `backend/assistant.py:210–246` `tests/test_live_and_assistant.py:104–138` · POST /assistant · browser RAM · T,B |
| 092 | Operations | Local SQLite persistence | Fully implemented and verified | Ops · Run on one computer | Checked application transactions only | KEEP | P1 | Restart, rollback and integrity checks passed on fixtures | `backend/app.py:76–98` `backend/storage.py:14–79` `tests/test_portal.py:71–115` · internal · all kinds · T,P |
| 093 | Operations | Optional MongoDB replica set | Implemented but not verified | Ops · Support an existing remote installation | No replica set, parity or retry test | DEFER | P2 | Keep compatibility pending demonstrated operational need | `backend/app.py:76–98` `backend/storage.py:81–117` `README.md:33–41` · internal · six collections |
| 094 | Operations | Synthetic demo and role shortcuts | Mock or dummy implementation | All · Demonstrate safely | Invented accounts, balances, scores and attendance | KEEP | P3 | Useful only in isolated temporary mode | `frontend/index.html:30–33` `frontend/js/main.js:6–32` `backend/app.py:86–96` `backend/app.py:150–181` `backend/database_setup.py:22–40` · POST /login in demo · temporary DB · T |
| 095 | Operations | Existing-account CSV attendance import | Partially implemented | Ops · Migrate legacy entries | General rows count but cannot be selected for editing | MODIFY | P1 | Require offering mapping and a reconciliation report | `backend/import_datasets.py:20–85` `backend/academics.py:22–28` `backend/academics.py:50–63` · CLI · S,T,E · P |
| 096 | Operations | Portrait folder importer | Implemented but not verified | Ops · Populate existing enrolments | Legacy folders, no consent check or approved fixture | MODIFY | P0 | Disable routine use until permission and provenance are enforced | `backend/import_datasets.py:20–85` `backend/vision.py:82–92` · CLI · S,E |
| 097 | Operations | Offline webcam and attendance CSV | Duplicate implementation | F · Operate a parallel manual file register | Different daily key, separate storage and no liveness | MERGE | P1 | Converge on supervised session review to avoid conflicting records | `model/predict_face.py:14–60` `model/attendance.py:8–31` `tests/test_portal.py:149–156` · CLI · CSV · T for writer only |
| 098 | Operations | Offline image diagnostics | Implemented but not verified | Ops · Count faces and compare reference images | Standalone paths may read private folders | DEFER | P3 | Keep diagnostics in a controlled test environment | backend/test_face_detection.py:1-16 backend/predict_single.py:1-13 `backend/vision.py:48–76` · CLI · local files |
| 099 | Operations | Standalone embedding export | Implemented but not verified | Ops · Write an NPZ file | Makes a separate sensitive copy, no training occurs | REMOVE | P1 | Exclude from routine distribution to reduce leakage | `model/train_model.py:1–19` `model/predict_face.py:14–60` · CLI · NPZ |
| 100 | Operations | Notebook and legacy H5 experiment | Implemented but not verified | Developer · Historical training exercise | Separate model, outputs and no reliable holdout evidence | REMOVE | P2 | Archive privately outside the deployment bundle | idp.ipynb cells 3–10, model/face_model.h5, `README.md:56–68` · notebook · local files |
| 101 | Operations | Windows launch, demo and stop scripts | Implemented but not verified | Ops · Start or stop local instances | Stop matches specific command lines, error hint fixed to 5000 | MODIFY | P2 | Report actual port and clearly separate console shutdown | Start Portal.cmd:3-9, Try Demo.cmd:2, Stop Portal.cmd:4-8, `backend/app.py:338–355` · CLI · local DB |
| 102 | Operations | Backup and recovery | Partially implemented | Ops · Restore after loss | Manual stopped-file instructions, no verified recovery drill | MODIFY | P0 | Encrypt copies and prove restoration before onboarding | `README.md:33–41` `backend/storage.py:14–37` · offline · all kinds |
| 103 | Operations | Versioned migration and recovery checks | Not implemented | Ops · Upgrade stored data safely | Create-if-missing DDL only | ADD | P1 | Rehearse mappings and rollback before new keys go live | `backend/storage.py:14–37` `backend/storage.py:81–96` · — · — |
| 104 | Operations | Production hosting and monitoring | Not implemented | Ops · Serve campus users securely | Development listener and advice only | ADD | P0 | Require TLS, protected configuration, health signals and logs | `backend/app.py:76–85` `backend/app.py:338–355` `README.md:68–80` · — · — |
| 105 | Operations | Protected audit and export log | Not implemented | A,Ops · Investigate abuse and changes | No complete access, download or biometric lifecycle trail | ADD | P0 | Provide independent accountability without logging images | `backend/accounts.py:17–20` `backend/app.py:252–255` `frontend/js/ui.js:71–84` · — · — |

## 6. Feature implementation status

A verified row passed a direct test of the stated outcome in an isolated local configuration. It makes no claim about other roles, scale, production security or model accuracy. Partial covers incomplete workflows and capabilities with only component-level evidence. Broken requires an observed incorrect outcome. Duplicate identifies overlapping contracts, even where one path worked. Each row has exactly one status and one recommendation.

| Status | Count |
|---|---:|
| Fully implemented and verified | 23 |
| Implemented but not verified | 12 |
| Partially implemented | 33 |
| Frontend only | 1 |
| Backend only | 1 |
| Mock or dummy implementation | 1 |
| Broken implementation | 4 |
| Duplicate implementation | 5 |
| Not implemented | 25 |
| **Total** | **105** |

| Action | Count | Meaning |
|---|---:|---|
| KEEP | 24 | Preserve the bounded behavior, including the isolated demo. |
| MODIFY | 46 | Retain the purpose and address the stated issue. |
| REMOVE | 2 | Exclude unnecessary features from distribution following approval. |
| MERGE | 5 | Unify overlapping flows with a compatibility period. |
| ADD | 20 | Supply essential capabilities missing today. |
| DEFER | 8 | Postpone optional capabilities or wider adoption. |

Twenty of the 25 absent capabilities are essential. The other five are optional. Three existing capabilities are also deferred. The two REMOVE items are separate from the five MERGE items. The 23 verified rows represent 23 of 80 existing capabilities, or about 29%. This ratio measures audit coverage under the stated classification, not an application success rate.

## 7. College management domain analysis

| Domain | Current fit | Institutional requirement and decision |
|---|---|---|
| Institution and curriculum | Low | A year of study and a branch narrow a list. Colleges also need an academic year, term, program, program version, section and subject offering. Multiple sections in the same branch currently collapse into one roster. |
| People and responsibility | Partial | Account creation and self-service work. Admins need lifecycle controls and validated imports. Faculty need effective teaching assignments. Add a narrowly scoped department reviewer. Keep one college administrator role unless governance demands separation. |
| Attendance | Partial | Manual review and student history are useful. Daily keys, missing finalization and current-roster joins invalidate official period counts, transfers and corrections. |
| Assessment | Partial | The 140-point view suits a specific scheme. Different maximums, retakes, release dates and semester results need independent assessment records. An entered CGPA cannot be treated as a computed transcript. |
| Communication | Low | A toast confirms an action only on the current screen. A student needs a private, durable shortage notice and correction channel. Class notices can share that inbox. |
| Operations | Low | Local usage is simple. Recovery, retention, access review, monitoring and reliable upgrades remain unproven. |

**Role boundaries.** A student should retain self-only records and an equal manual alternative. A faculty member should teach assigned offerings, see a minimal roster, submit drafts and request corrections. A department head should review exceptions and aggregate only within assigned departments. A college administrator should configure the institution and accounts. Separate biometric stewardship and result approval as permissions when the institution assigns them. A platform super administrator, finance team and parent portal have no established need in this scope.

## 8. Essential features to retain

- Keep one login and one shared dashboard shell, guarded server routes, hash-based passwords and token rotation. Preserve the student isolation tests when adding department access.
- Preserve manual attendance as a first-class path. Keep visible unmarked rows, individual review, batch validation and explicit save. A student without a photo must receive the same opportunity for attendance.
- Keep optional photo reference and live suggestions separate. Preserve ambiguity rejection, review of existing absences and camera release. Never turn failed recognition into an automatic absence.
- Preserve pending versus zero marks, subject summaries, history, filtered downloads and student access to saved results. Keep deterministic assistant calculations with explicit sources.
- Retain the small local development footprint, disposable fictional demo and transaction tests. Keep the demo isolated from real accounts and production configuration.

## 9. Features requiring modification

| Finding | Evidence and consequence | Required acceptance test after approval |
|---|---|---|
| Staff access and field disclosure · 009, 017, 053, 063, 089 | A different-department instructor received HTTP 200 and the fee field. The same policy allows class edits and assistant queries. | A teacher assigned to section A receives a denial for B across records, image, export, grades, camera and assistant. Even an assigned teacher receives no fee or unnecessary contact details. |
| Temporal integrity · 018, 044, 046–048 | A second daily save replaced the first, and a transfer changed where old attendance was reported. Partial saves leave no row for unresolved students. | Two same-day meetings survive independently, retrying either is idempotent, a transfer leaves previous reports unchanged and finalization blocks unresolved rows. |
| Eligibility · 050–054, 095 | The filter uses a rounded string. A legacy General entry can affect overall attendance outside the course selector. | Use one exact policy decision across roster, assistant, student view, CSV and notices. Quarantine unmapped imports until reconciled. |
| Revisions and departure · 020, 027, 048, 056 | Academic writes replace values. Deleting a student erases linked records. A summary event cannot reconstruct them. | Archive access without losing lawful academic history. Restore a record and reconstruct each authorized change with actor, time, reason and prior value. |
| Biometrics · 058–071, 096 | Enrollment places a reusable portrait and vector in the account. Neither protection at rest nor operational accuracy is established. | Demonstrate lawful enrolment, denial to unrelated users, withdrawal and verified purge, plus a documented independent performance evaluation. |
| Academic answers and exports · 055, 084–090 | A spelled-out duration silently selected a default. The register can export current edits before save. | Confirm uncertain parameters, mark drafts clearly and match released totals to the selected offering and period. |

## 10. Unnecessary features recommended for removal

**Two capabilities qualify.** Exclude the standalone NPZ embedding export (099) from ordinary distribution because it creates another portable biometric store without an operational owner. Archive the notebook and old H5 experiment (100) in a restricted research location after checking retention obligations. They do not power the active vision path. Neither has been deleted.

Separately, package only runtime dependencies. Copied Python source, foreign virtual environments, old dlib wheel, unused Haar cascade, bundled database shell, old screenshots, reference archives and generated files are packaging issues, not additional features. No paid AI requirement, social feed, personal messaging, generic open-ended chatbot, emotion analysis, GPS tracking, blockchain, always-on surveillance or unused top-level admin module was found in the application. The three ONNX models perform different jobs. The three role templates share a shell and serve distinct audiences.

## 11. Duplicate features recommended for merging

| ID | Overlap | Compatible consolidation |
|---|---|---|
| 041 | A separate roster URL and the roster embedded in the register | Keep one scoped roster projection. Check external consumers before retiring the standalone read. |
| 062 | Two scan URLs already point to the same handler | Document the current JSON interface. Keep the legacy path and multipart adapter through a measured transition. |
| 064 | Two photo URLs resolve the same image and one ignores branch | Authorize by student and purpose in one handler. Deprecate the misleading branch path. |
| 075 | A single marks POST wraps one row in the shared batch logic | Keep the batch contract canonical, including expected version. Adapt older clients before removal. |
| 097 | Offline CSV and online register both record attendance with different keys | Introduce one session-based review and import contract. Keep an offline client only if connectivity requires it. |

These are overlapping interfaces or workflows. Several already share functions. Removing a URL without consumer review would risk compatibility.

## 12. Missing essential features

The 20 ADD rows form four release requirements.

1. **Governance and people** — assigned faculty authorization (009), department oversight (010), durable student identity and lifecycle (019), cohort import (022), college metadata (030) and teaching allocation (036).
2. **Academic time and decisions** — academic years and terms (033), calendar (037), timetable and meeting selection (038), controlled disputes (049), explicit eligibility policy (051), term publication (077) and configurable assessment instances (078).
3. **Oversight and communication** — scoped department reporting (057), class notices (081) and private shortage notifications (082).
4. **Protection and operations** — governed biometric storage (071), migration checks (103), production hosting and monitoring (104) and protected audit events (105).

A missing capability may depend on modification of an existing one. For example, new terms require upgrading existing section, subject, daily attendance and marks structures. Those changes are counted under MODIFY.

## 13. Optional features to defer

Defer the five absent extras — a super administrator (011), room inventory (039), examination logistics (079), assignment submissions (080) and a full leave system (083). A room label, an exception reason and links to an existing learning system meet narrower needs. Preserve basic browser printing (015) and restricted diagnostics (098) without investing in certificate generation or a diagnostic dashboard. Defer wider MongoDB adoption (093) until demand and test evidence justify a second production store. CSV already meets routine spreadsheet exchange needs. No paid API, large generative model or microservice is justified.

## 14. Frontend audit

**Navigation and consistency.** `frontend/base.html:4–14` supplies the title, icon, stylesheet, JS entry point and status region. `frontend/dashboard.html:2–55` owns role navigation, class selectors and dialogs. Admin gets directories, attendance, marks, reports and activity. Faculty gets attendance, marks, reports and profile. Students get overview, attendance, marks and profile. All get the assistant. No duplicate full dashboards or dead navigation links were observed on the exercised paths. Hardcoded year defaults, server constants, grading labels and the 75% target restrict institutional fit.

**Behavior and integration.** `frontend/js/main.js:55–107` uses a generation counter to ignore superseded reads, asks before discarding class edits and renders loading and retry states. `frontend/js/ui.js:12–69` centralizes fetch, error text, busy controls, DOM construction and tables. Password, email, numeric and file controls have complementary server validation. Empty sections provide actionable messages. Refresh after a directory edit resets the search, observed in Chrome. Filter changes trigger a reload and a separate Load class button can repeat it. The browser assumes a JSON response even for intermediary errors. Add actionable handling for timeouts, non-JSON failures and expired sessions with unsaved work.

**Accessibility and devices.** Labels, focus styles, table header scope, live regions, named row controls and native dialogs are strengths. In Chrome, setup had zero document-width overflow at 1366, 900 and 390 CSS pixels. Student overview and chat had zero at 390. Narrow tables still need long-name, keyboard, zoom and screen-reader testing. Add equivalent nonvisual guidance and keep staff-assisted capture optional. Camera overlays, contrast, print layout and mobile OS permissions lack complete coverage. No console errors, page exceptions or HTTP failures were collected in the successful walkthrough. This is limited to the visited paths.

**Data delivery.** Directory search filters the full response locally. Detail opens four parallel requests, overview three, attendance two. The per-view export can contain unsaved state. Show scope, term, meeting, draft status and generation time, narrow fields and record sensitive downloads. Print and CSV do not constitute a verified transcript.

## 15. Backend and API audit

The Flask factory, role decorator, shared register logic and adapter boundary are appropriate for the current scale. The isolated application registered **32 Flask rules**. Dynamic selectors expand some rules into several URLs. The table groups those URLs by contract. Curly braces represent variable segments.

| HTTP interface | Enforced access and current behavior | Source |
|---|---|---|
| GET /, /{css,js,images}/{file} | Public sign-in/setup and selected asset folders. Templates remain outside static routing. | `backend/app.py:130–140` |
| POST /setup, /login, /logout, /password | Loopback first owner, role sign-in, local logout and authenticated password change. Mongo setup uses a CLI. | `backend/app.py:141–195` |
| GET /admin, /faculty, /student | Signed-in role must match the requested dashboard. | `backend/app.py:197–205` |
| GET, POST /admin/{students,faculty} and GET, PUT, DELETE /admin/{students,faculty}/{id} | Administrator only. Search filters, creation, detail, update and hard deletion. | `backend/app.py:206–250` |
| GET /admin/activity, /faculty/data/{id} | Admin event list. Faculty profile is self or admin. | `backend/app.py:252–265` |
| GET /student/data/{roll}, /student/photo/{roll}, /student/image/{roll}/{branch}, /subjects | Student self or any staff for records. All signed-in roles can read subjects. | `backend/app.py:267–284` |
| GET /students/{year}/{branch}, /register | Admin or faculty. A date selects attendance. Its omission selects marks. | `backend/academics.py:66–75` |
| POST /attendance/manual, /marks, /marks/section | Admin or faculty. Optional version, roster membership and typed batch checks. | `backend/academics.py:77–126` |
| GET /marks/{roll}, /attendance/student/{roll}, /attendance/history/{roll} | Student self or any staff. No offering or term boundary. | `backend/academics.py:128–147` |
| GET /attendance/section/{year}/{branch} | Admin or faculty. Uses all records for current roster members. | `backend/academics.py:148–157` |
| POST /faculty/attendance, /faculty/attendance/face | Admin or faculty. JSON or guarded multipart image reference, without a database attendance write. | `backend/app.py:286–307` |
| POST /attendance/live/start, /attendance/live/frame, /attendance/live/stop | Admin or faculty. Per-login scan ownership and ordered frames. | `backend/live.py:89–128` |
| POST /reload_faces, GET /debug/face | Admin only. Rebuild stored references or count coverage. | `backend/app.py:308–329` |
| POST /assistant | All signed-in roles. Student identity is bound to session. Faculty can select any valid section. | `backend/assistant.py:210–246` |

**Validation and errors.** JSON object checks, typed identifiers, date and subject checks, bounded marks and all-or-nothing writes reduced malformed data in tests. `backend/app.py:117–129` maps ValueError to 400, preserves HTTP errors and logs unexpected exceptions with a generic 500 response. APIs mix arrays, objects, status wrappers and duplicate message/error keys. Define one documented error shape with stable codes, field references and request IDs. No versioned public API specification or structured operational trace was found.

**Concurrency.** SQLite begins write transactions immediately. Login hashing and bulk re-enrolment can hold the single writer. The register hash detects changed rows when submitted, but unversioned clients can overwrite them. Mongo operations use transactions for writes without demonstrated conflict retries. Scan state uses locks in one process. Neither a successful login nor a correct class membership validation proves the teacher is assigned to the class. Enforce these decisions inside every service operation, including import, photo, report and assistant paths.

## 16. Database audit

**Physical model.** `backend/storage.py:7–79` implements one SQLite table, `records(kind TEXT, ident TEXT, data TEXT)`, with non-null columns, a composite primary key on kind and ident, and JSON expression indexes by student and section. Ident is a serialized ordered key array. The adapter parameterizes values, uses a list via json_each and upserts by primary key. A read starts a transaction and a write uses BEGIN IMMEDIATE with a ten-second connection timeout. MongoDB uses six collections with corresponding unique indexes, replacement upserts and session transactions for writes (`backend/storage.py:81–117`).

| Kind | Current identity | Missing relationship or constraint |
|---|---|---|
| admins | username | College, formal permissions and reliable cross-role actor identity |
| faculty | faculty_id | Department ID, effective teaching assignments, staff lifecycle |
| students | roll_no | Stable person key, registration number, status, enrolments and separate biometric record |
| attendance | roll_no + subject + date | Offering, meeting, eligible membership, recorder, source and revision |
| marks | roll_no + subject | Term, component, exam attempt, publication state and reviewer |
| activity | event_id | Durable actor and role, affected record, before and after values, reason and protection |

All six logical kinds have callers. No unused active table was identified. The adapter does not provide foreign keys, JSON shape checks, academic reference constraints or protection against key and document disagreement. The activity ID combines UTC time with a random suffix. Ordering by identity is only approximately chronological for events sharing a millisecond. The SQLite test reported integrity **ok**, a primary-key index plus two expression indexes, no declared foreign keys, zero orphan academic rows after fixture deletion and zero remaining fixture attendance rows after cascade. Duplicate IDs and batch rolls were rejected. These are isolated results only. The state of any existing institutional data and Mongo indexes remains unknown.

**Historical correctness.** `backend/academics.py:31–48,148–157` selects current students and then all their attendance by roll. There is no effective date or class snapshot. A transfer changes the historical class list. Repeating a subject later can replace old marks. The CLI accepts General, but the editable subject list omits it. The offline file keys on roll and day regardless of subject. Treat ambiguous rows as unresolved migration work.

**Corrected logical model, proposed only**

```text
College → Department → Program → Curriculum version → Subject requirement
College → Academic year → Term
Program + intake + Term → Section → Enrolment ← Student
Section + Subject + Term → Offering ← Teaching assignment → Faculty
Offering → Timetable slot → Class session → Attendance entry ← Enrolment
Attendance entry → Revision / correction decision
Offering → Assessment → Attempt / score ← Enrolment → Published term result
Account → Roles and scoped grants      Student → Restricted biometric reference
```

Use immutable internal keys, unique institutional registration IDs and explicit foreign keys. Validate that the enrolment, session and assessment share an offering and effective date. Prevent overlapping memberships or staff bookings where policy prohibits them. Uniqueness should cover session plus enrolment and assessment plus enrolment plus attempt. Keep scheduled, cancelled, held, draft, submitted and locked states distinct. A replacement meeting must have its own identity. Preserve original actor, authorizing reviewer and version for corrections. Keep time zone, holidays, exemptions and policy version with the decision context.

**Migration and recovery.** No numbered migration history was found. After approval, inventory duplicates, unresolved identities, missing references and contradictory rows on a protected copy. Take an encrypted backup and restore it into an isolated environment first. Introduce versioned schema changes, map legacy identifiers, quarantine unresolvable subject/date rows and reconcile totals before and after by student, offering and term. Never infer two historic periods from one daily row. Require sign-off and rollback criteria. The README describes copying a stopped SQLite file. Scheduled protected copies, restoration tests, retention, recovery objectives and a Mongo recovery plan remain outstanding.

## 17. AI/ML audit

| Function | Implementation and integration | Evidence and limitations |
|---|---|---|
| Detection | `backend/vision.py:14–26,48–76` decodes approved image types, applies orientation, converts RGB, downsizes within 1280 px and uses OpenCV YuNet at 0.85. Only the first 32 detections are processed. | Gray input yielded no candidates. The cap is a code limit, not a demonstrated class capacity. Small, obscured and poorly illuminated faces need separate testing. |
| Recognition | Aligned SFace features are normalized. `backend/vision.py:82–123` compares with enrolled class references using cosine similarity. Reject nonfinite scores, best below 0.45 and a lead below 0.06 when a runner-up exists. | Blank input produced a 128-component feature. This confirms inference availability only. No measured false match, false nonmatch, duplicate-enrolment detection or identity accuracy. Scores are similarities, not calibrated probabilities. |
| Passive presentation check | Anti-Spoof-MN3 on 128×128 normalized RGB crops. A crop smaller than 80 px on either dimension or outside frame bounds gets no score. Live path accepts scores in [0.65, 1]. See `backend/vision.py:29–45` and `backend/live.py:44–53`. | File digest matched and a synthetic crop produced a finite score. No real presentation-attack performance measurement. The README attributes the pretrained model to CelebA-Spoof. No local retraining observed. |
| Active challenge | Per recognized roll, initialize at center, confirm center, randomly prompt left or right, then require a return. Minimum 0.15 s between updates and 0.8 s total. Progress restarts after a gap over four seconds or duration over 20 seconds. | Mocked observations tested independent turns, a wrong direction, weak signals, timeout, duplicates and unknowns. This demonstrates control logic only. |
| Live session | `backend/live.py:89–128` binds scans to role, account and login. Sequential frames, 64-scan cap and idle cleanup after 90 seconds on subsequent requests. `frontend/js/live.js:84–128` schedules the next sample after the response. | Fake camera preview and stop succeeded. Challenges are keyed to predicted identity. The scan retains the section after validating subject and date. A recorded manual save has no proven link to a specific scan, period or source. |
| Academic assistant | `backend/intents.py:9–100` uses 94 synthetic examples over six intents, normalized word, bigram and character trigram TF-IDF, cached ridge regression with 0.45 regularization and a 0.23 rejection threshold. Rules handle exceptions, context and percentages. | Classifier routes to read-only functions. Selected attendance, target, marks, profile, class and fallback tests passed. Some inputs need clarification. There is no held-out performance estimate. |

**Where AI helps.** Face detection, matching and passive spoof scoring perform distinct tasks. A lightweight language model can improve access to reports. Exact arithmetic, authorization, corrections and official eligibility belong in deterministic code. The assistant sends no observed external AI request. Its context is client-supplied, so the server must continue to enforce identity and class permission independently. It cannot answer deadlines, provide live examination information or teach arbitrary course material. Revision exercises use preset tasks.

**Review and failure policy.** Enrollment requires exactly one detected face and an empty photo clears both stored fields. Photo reference returns potential names and a false live-verification flag. It leaves the register alone. Live matches fill blank rows for review and flag pre-existing absences for staff. Weak, duplicate, unknown, small or missed faces cannot independently record an absence. The bulk conversion control still needs deliberate confirmation. Preserve manual parity, prevent coercion and offer a correction route for both false acceptance and false rejection.

**Evaluation needed.** Thresholds are source constants. Version them after controlled testing using separately authorized participants or appropriately licensed non-student evaluation material. Split by identity and capture session. Include unknown people, varying distances, lighting, eyewear, occlusion, group sizes, print and display presentations, different cameras, accessibility needs and replay risk. Measure false acceptance, false rejection, missed detections, attack acceptance, genuine rejection, per-group sample sizes and uncertainty, completion time and CPU latency. Agree limits before testing. Validate the assistant on independent paraphrases, numbers in words, rejected queries, unsupported subjects and exact numerical answers. No accuracy, fairness, spoof-resistance or classroom throughput claim is warranted. No additional dataset or model training was needed for this audit.

**Model provenance.** The three bundled files passed their configured SHA-256 or SHA-384 checks. `backend/fetch_models.py:6–46` lists restoration sources. The live loader checks the anti-spoof digest. The main detector and recognizer are created from file paths. Verify all assets before release and keep the three accompanying license files. `model/train_model.py:1–19` prepares reference embeddings. The notebook training experiment and old H5 file are absent from the serving pipeline. Retain the current CPU-first libraries until measured limitations justify changes.

## 18. Security and privacy audit

**Security decision — no shared deployment with real records.** This was an authorized code review and isolated application behavior check. No production probing, third-party penetration testing or compliance certification was performed.

| Area | Evidence and risk | Required treatment |
|---|---|---|
| P0 · Authorization | Students were denied cross-account records, other faculty profiles were denied and admin endpoints were protected. The broad staff policy in `backend/app.py:37–66,257–307` exposes other students' profile fields and permits photo retrieval where present. Academic, assistant and scan routes lack teaching scope. | Default deny. Require effective assignment or explicitly scoped grant for each object, action and field. Apply to summaries, lists, downloads and both photo routes. Use allowlisted responses in place of relying only on the PRIVATE exclusions. |
| P0 · Biometric protection | `backend/vision.py:82–92` stores base64 JPEG and reusable numeric embedding with the ordinary student document. Base64 is reversible encoding. Application-level encryption, consent history, retention timer and backup erasure evidence were absent. | Separate restricted storage, encrypt with independently controlled keys, document purpose and expiry, minimize photo retention, verify withdrawal, restrict exports and record access. Do not store classroom frames. |
| P0 · Credentials | No active fixed production password or API key was identified in reviewed first-party runtime code. Tests contain synthetic fixed credentials. The README warns of an earlier exposed cloud password. Rotation cannot be confirmed. Legacy plaintext comparison persists until login. | Confirm revocation and credential rotation before any reconnection. Force a time-bounded legacy reset, remove plaintext on migration and keep secrets outside source. Review distribution history privately. |
| P0 · Records and accountability | Account deletion cascades to academic rows. Unversioned saves work. Activity lacks prior values, per-student change reasons and reliable access/export history. | Separate account disablement, academic retention and lawful erasure. Protect revision logs and backups. Restrict bulk export fields and require institutional purpose. |
| P1 · Authentication | Werkzeug password hashing, session token checks, minimum eight characters for new passwords and token renewal were observed. Demo shortcuts are guarded by isolated demo mode. Logout clears the current cookie. The default secret changes at restart. | Use stable protected signing material, privileged MFA where practical, individual session revocation, maximum age and fair throttling. Provision the first administrator before exposing a proxy. Exclude demo mode from production. |
| P1 · Transport and requests | HttpOnly, SameSite=Lax, eight-hour configured lifetime, no-store, CSP, frame denial, same-origin checks and JSON or custom-header checks exist. Incorrect Origin was rejected. Missing Origin defaults to host. Secure cookie depends on configuration. | Require HTTPS, expected hosts, trusted proxy settings and explicit CSRF assurance for all writes. Test after proxy configuration. Keep configuration and logs free of secrets. |
| P1 · Injection and rendering | Bound SQLite values, internal field names, typed application filters, Jinja escaping and DOM text insertion reduce SQL, NoSQL and script injection risks. No direct user-supplied database expression was observed in examined paths. CSV values are quoted and common formula prefixes escaped. | Retain typed allowlists, add regression tests for untrusted strings, check exports in supported spreadsheet clients and review all new data sinks. These observations do not prove immunity. |
| P1 · Uploads and workload | 9 MiB request limit, 6 MiB client file check, live frame string cap of 2.5 million characters, supported formats and decoded size limits. Model loading, decoding and hashing consume CPU. | Apply consistent server file limits, request budgets, upload timeouts and per-user scan limits. Keep image libraries patched. Avoid payload logging and private filenames in operational errors. |
| P1 · Local artifacts | Reference folders, archive, notebook outputs, offline CSV, possible embedding exports and old screenshots can outlive student accounts. Ignore rules alone do not secure files. | Limit file permissions, inventory copies and recipients, exclude private files from source and releases, define retention and test deletion and recovery across copies. |

**Applicable privacy review.** Rupee amounts and en-IN formatting suggest an Indian deployment, but the institution and governing jurisdiction have not been confirmed. For India, the [official commencement notification G.S.R. 843(E), 13 November 2025](https://upload.indiacode.nic.in/showfile?actid=AC_CEN_45_0_00003_2023-22_1763464807080&filename=c56ceae6c383460ca69577428d36828b.pdf&type=hindinotification#page=2) phases commencement, including an 18-month period for many substantive provisions. As of 18 December 2026, do not assume every obligation is already operative. Check the [official Digital Personal Data Protection Rules, 2025](https://www.meity.gov.in/static/uploads/2025/11/53450e6e5dc0bfa85ebd78686cadad39.pdf?v=20261014064559#page=24), subsequent notifications, applicable existing law and college record rules with the institution's privacy lead before use.

Document the responsible office, lawful basis for each purpose, notice, data minimization, processing locations, authorized processors, withdrawal where applicable, age and guardian requirements, access and correction, grievance handling, retention schedules, incident response and breach escalation. Assess whether retaining a photograph after enrolment is necessary. Provide an equivalent manual procedure without academic penalty. No real student or biometric record appears in this report.

## 19. Performance audit

**Target** — Windows 11, Ryzen 5 5600H, 8 GB RAM, CPU-first operation. These are design constraints supplied for the review. The test is a local sample and does not certify a particular processor, operating system build, memory ceiling or sustained camera rate.

**Measured report path.** A temporary SQLite fixture contained 60 fictional students × four subjects × 30 dates = 7,200 attendance rows in one class, plus 503 entries in a separate boundary class. After one warm-up, ten sequential Flask test-client reads of the section endpoint took a median **42.325 ms** (range **40.43–51.99 ms**) and returned **6,042 bytes** each for the 60-member report. The observed query plan used the by_student expression index for the roster query against attendance. Timing excludes network, browser rendering and concurrent traffic. Fixture creation used direct store writes. These numbers cannot support a campus capacity claim.

| Resource | Evidence | Practical improvement |
|---|---|---|
| Frontend | About 59 KB of first-party frontend files before branding. No large client framework. No-store applies even to static assets. | Keep the current client. Version and cache public static files only. Page directories and load detail on demand. |
| Vision | Active files total about 51.2 MB on disk. A global lock serializes detector, recognition and passive check work. Each frame retrieves the roster and rebuilds the comparison matrix. | Keep one in-flight frame. Profile groups before scaling. Cache only scoped, short-lived reference matrices with invalidation. Bound concurrent work and skip vision when manual mode suffices. |
| Live traffic | JPEG data URLs add base64 overhead. The next sample waits 240 ms after a response. Even without processing delay the scheduling ceiling is about 4.2 samples per second. | Measure latency and adapt resolution or interval. This ceiling is theoretical. Avoid continuous capture or background analysis. |
| Storage | Class reports parse all matching history in Python. Directory filtering loads complete lists. Account lookup by arbitrary ID field has limited JSON indexes. SQLite serializes writes. | Add bounded term queries, use indexed identity lookups and aggregate in the database after schema correction. Keep expensive model operations outside write locks. |
| Workspace | Old H5 about 286.9 MB, bundled shell about 168 MB, copied Python sources about 94 MB, three backend environments about 665 MB, root environments about 231 MB. | Build a clean release from an allowlist. Keep one reproducible Python environment. Disk sizes are not resident memory measurements. |
| Services | Optional Mongo driver installed locally, optional cloud adapter, process-local scan and throttle state. No required paid dependency or additional AI service was identified. | Keep SQLite for development, avoid parallel local services and test a single production deployment topology before introducing more infrastructure. |

No peak RAM, power, GPU, camera throughput, concurrent writer or prolonged load measurement was made. The Windows stop script only targets specified process command lines. No existing server was stopped or reused for test traffic.

## 20. Testing and runtime verification results

**Isolation.** All active database tests used disposable SQLite paths set before the application import, random session secrets and fictional records. Mongo configuration was removed in each test process. Chrome used a temporary loopback server on a free port and a synthetic media stream. No production connection, stored student photograph, physical camera, private CSV or historical account was used. Commands ran from the workspace root.

| Run | Result | What it established |
|---|---|---|
| Source and Git | Source available. Git status and root lookup failed with “not a git repository”. | Review is a filesystem snapshot. No diff or prior history is implied. |
| Dependencies and frontend | pip check reported no broken requirements. All six JS files passed node --check. | Existing environment resolves. No application bundle step exists. Jinja rendering and assets were exercised through Chrome. |
| T · Automated tests | **12 of 12 selected tests passed** in 11.109 seconds. Two additional cases were excluded. | Authentication, privacy, password invalidation, malformed input, duplicate IDs, rollback, future dates, wrong section, stale writes, marks, restart, deletion, offline duplicate handling, target math, synthetic live checks and assistant behavior. |
| P · Startup, API and SQLite | Factory initialized 32 route rules. Faculty create, edit, duplicate 409, deletion and subsequent 401 worked. Integrity check ok. | Also reproduced undue faculty access, overwrite, transfer, incomplete denominators and aggregate-only audit logging. A completed probe includes adverse findings. |
| P · Import and image smoke | Three synthetic CSV rows gave one General entry and two skipped rows. Re-reading added none. Gray and invalid enrolment returned 400. Empty-reference photo scan returned 400. Live gray frame returned no matches. | Empty reload and coverage paths ran. Three model digests matched, feature shape was 1×128 and the passive model returned a finite value. No positive recognition conclusion. |
| B · Browser workflow | Chrome walkthrough completed with **zero captured console errors, page exceptions or failed HTTP responses**. Six CSV downloads had 2, 2, 2, 3, 2 and 2 lines including headers. | Setup, dashboard branding, people creation, search, edit, activity, faculty and student login, fake preview, released stream, two-student register, risk filtering, detail, zero marks, average answer, profiles, student history, assistant clearing and logout. Download line counts do not prove every field is correct. |
| L · Timing and policy boundary | Ten successful measured requests after warm-up. Separate Chrome check reproduced **zero** students in the shortage report versus **one** student–subject result in the assistant. | 377/503 is about 74.9503%. The report compares a formatted 75.0% string. The assistant compares integer counts. Branch sign-in checks, other-faculty denial, faculty admin denial and frame protection header also passed. |
| Assistant examples | 6/8 then three misses yielded 54.5%. Reaching 90% takes 12 consecutive attendances. A goal of 85% requires 82/100 with 37 internal points. Subject follow-up returned 81/100 in its fixture. | Verified arithmetic on explicit examples. A request for a four day revision schedule returned seven days, while the digit 4 returned four. |

**Errors, exclusions and interpretation.** The first custom API harness left a SQLite connection open at temporary cleanup, giving Windows error 32 after its assertions. Explicitly closing the harness connection resolved the cleanup error on rerun. No application source was changed for testing. The named tests `test_faces_and_dataset_import` and `test_three_portraits_detected_in_one_frame_and_not_accepted_as_live` reference the supplied portrait folders (`tests/test_portal.py:116–138`, `tests/test_live_and_assistant.py:52–72`). The supplied browser script also loads portraits (`tests/browser.py:28–45` and its later camera flow). It was replaced for this review by the temporary procedure below. The earlier 14-test report and its portrait result were not counted. Test successes describe the assertions exercised. They do not cancel the observed failures.

**Commands and reproducibility.** The following PowerShell commands cover source discovery and prerequisite checks. The expandable blocks contain the actual isolated verification invocations, including the corrected API run. They are audit evidence, separate from the application. They require the existing local Python environment and installed Chrome. The boundary tests intentionally document the current defects.

```powershell
Get-ChildItem -Force -Name
git status --short --branch
git rev-parse --show-toplevel
Get-Content README.md
Get-Content PROJECT_REPORT.md
.\.portal-venv\Scripts\python.exe -B -m pip check
Get-ChildItem frontend/js/*.js | ForEach-Object {node --check $_.FullName; Write-Output "$($_.Name) $LASTEXITCODE"}
```

<details>
<summary>T · Isolated unittest selection</summary>

```powershell
@'
import os, tempfile, pathlib, secrets
tmp=tempfile.TemporaryDirectory()
root=pathlib.Path(tmp.name)
os.environ.pop("PORTAL_MONGO_URI",None)
os.environ["PORTAL_DB"]=str(root/"audit.sqlite3")
os.environ["PORTAL_HTTPS"]="0"
os.environ["PORTAL_SECRET"]=secrets.token_hex(32)
import unittest
exclude={"test_faces_and_dataset_import","test_three_portraits_detected_in_one_frame_and_not_accepted_as_live"}
def leaves(suite):
 for case in suite:
  if isinstance(case,unittest.TestSuite): yield from leaves(case)
  elif case._testMethodName not in exclude: yield case
suite=unittest.TestSuite(leaves(unittest.defaultTestLoader.discover('tests',top_level_dir='.')))
result=unittest.TextTestRunner(verbosity=2).run(suite)
assert result.wasSuccessful() and result.testsRun==12
tmp.cleanup()
'@ | .\.portal-venv\Scripts\python.exe -B -X utf8 -
```

</details>

<details>
<summary>P · Isolated API, data and CPU smoke checks</summary>

```powershell
@'
import os, tempfile, pathlib, secrets
tmp=tempfile.TemporaryDirectory()
root=pathlib.Path(tmp.name)
os.environ.pop("PORTAL_MONGO_URI",None)
os.environ["PORTAL_DB"]=str(root/"audit.sqlite3")
os.environ["PORTAL_HTTPS"]="0"
os.environ["PORTAL_SECRET"]=secrets.token_hex(32)
from backend.app import app
from backend.import_datasets import read_import
from backend.academics import summary
from backend import vision
import sqlite3,base64,io,time,hashlib,cv2,numpy as np
from PIL import Image
from datetime import date
from backend.fetch_models import ROOT,MODELS,PAD_DIGEST,PAD_PATH
app.testing=True
a,f,s=[app.test_client() for _ in range(3)]
print('route rules',len(list(app.url_map.iter_rules())))
pwd=secrets.token_urlsafe(18)
def post(c,path,body,code=200):
 r=c.post(path,json=body)
 assert r.status_code==code,(path,r.status_code)
 return r.json
def put(path,body,code=200):
 r=a.put('/admin/'+path,json=body)
 assert r.status_code==code,(path,r.status_code)
base=dict(name='Audit Example',password=pwd)
post(a,'/setup',dict(base,id='local'))
post(a,'/admin/faculty',dict(base,faculty_id='T1',department='Arts'))
put('faculty/T1',dict(name='Teacher One'))
assert a.get('/admin/faculty/T1').json['name']=='Teacher One'
post(a,'/admin/faculty',dict(base,faculty_id='T1'),409)
for roll,branch in [('QA01','csbs'),('QA02','csbs'),('QA03','ds')]:
 post(a,'/admin/students',dict(base,roll_no=roll,year='3rd Year',branch=branch,department='Science',fee_balance=500))
post(f,'/login',dict(role='faculty',id='T1',password=pwd))
post(s,'/login',dict(role='student',id='QA01',password=pwd))
assert len(a.get('/admin/students?branch=DS').json)==1
assert f.get('/faculty/data/T1').json['name']=='Teacher One'
assert len(f.get('/subjects').json)==4
print('Faculty other department',f.get('/student/data/QA03').status_code,'fee field', 'fee_balance' in f.get('/student/data/QA03').json)
q=dict(year='3rd Year',branch='csbs',subject='ML',date=date.today().isoformat())
for status in ('Present','Absent'):
 post(f,'/attendance/manual',dict(q,records=[dict(roll_no='QA01',status=status)]))
print('same-day saves',len(s.get('/attendance/history/QA01').json),'last',s.get('/attendance/history/QA01').json[0]['status'])
getreport=lambda b:f.get('/attendance/section/3rd%20Year/'+b).json
print('partial roster totals', [row['subjects']['ML'] for row in getreport('csbs')])
put('students/QA01',dict(branch='ds'))
print('after transfer',len(getreport('csbs')),[(r['subjects']['ML']) for r in getreport('ds')])
print('audit fields',list(a.get('/admin/activity').json[0]))
for item in ['Build a four day revision schedule','Build a 4 day revision schedule','What if I miss 3 ML classes?']:
 print(item,post(s,'/assistant',dict(question=item))['answer'].splitlines()[0])
out=io.BytesIO()
Image.new('RGB',(320,240),'gray').save(out,'JPEG')
image=base64.b64encode(out.getvalue()).decode()
put('students/QA02',dict(photo=image),400)
put('students/QA02',dict(photo='invalid'),400)
post(f,'/faculty/attendance/face',dict(q,image=image),400)
assert a.get('/debug/face').json['encodings_loaded']==0
assert post(a,'/reload_faces',{})['loaded']==0
scan=post(f,'/attendance/live/start',q)
print('empty live',post(f,'/attendance/live/frame',dict(scan=scan['scan'],sequence=1,image=image)))
post(f,'/attendance/live/stop',dict(scan=scan['scan']))
assert all(hashlib.sha256((ROOT/(n+'.onnx')).read_bytes()).hexdigest()==h for n,h in MODELS.items())
assert hashlib.sha384(PAD_PATH.read_bytes()).hexdigest()==PAD_DIGEST
frame=np.zeros((128,128,3),np.uint8)
print('model checksums pass. blank inference',vision._recognizer.feature(frame).shape, np.isfinite(vision._live_score(frame,(0,0,128,128))))
csv=root/'import.csv'
csv.write_text('Roll Number,Time,Status\nQA01,'+q['date']+',Present\nQA01,'+q['date']+',Present\nQA02,invalid,Present\n')
with app.config['STORE'].open(True) as db:
 _,entries,skipped=read_import(db,[],csv)
 print('CSV',len(entries),len(skipped),entries[0]['subject'])
 db.save('attendance',entries[0])
 assert len(read_import(db,[],csv)[1])==0
print('summary',[(r['subject'],r['percentage']) for r in s.get('/attendance/student/QA01').json if r['total']])
assert a.delete('/admin/faculty/T1',json={}).status_code==200
assert f.get('/subjects').status_code==401
assert a.delete('/admin/students/QA01',json={}).status_code==200
with sqlite3.connect(os.environ['PORTAL_DB']) as con:
 print('integrity',con.execute('PRAGMA integrity_check').fetchall())
 print('indexes',con.execute('pragma index_list(records)').fetchall())
 print('FK',con.execute('pragma foreign_key_list(records)').fetchall())
 print('orphan records',con.execute("""SELECT COUNT(*) FROM records x WHERE x.kind IN ('attendance','marks') AND NOT EXISTS (SELECT 1 FROM records y WHERE y.kind='students' AND json_extract(y.data,'$.roll_no')=json_extract(x.data,'$.roll_no'))""").fetchone())
 print('FK deletion check',con.execute("select count(*) from records where kind='attendance'").fetchone())
con.close()
print('API checks complete')
tmp.cleanup()
'@ | .\.portal-venv\Scripts\python.exe -B -X utf8 -
```

</details>

<details>
<summary>B · Chrome with a synthetic camera</summary>

```powershell
@'
import os, tempfile, pathlib, secrets
tmp=tempfile.TemporaryDirectory()
root=pathlib.Path(tmp.name)
os.environ.pop("PORTAL_MONGO_URI",None)
os.environ["PORTAL_DB"]=str(root/"audit.sqlite3")
os.environ["PORTAL_HTTPS"]="0"
os.environ["PORTAL_SECRET"]=secrets.token_hex(32)
from backend.app import app
from werkzeug.serving import make_server
from threading import Thread
from playwright.sync_api import sync_playwright,expect
import logging
logging.getLogger("werkzeug").disabled=True
server=make_server('127.0.0.1',0,app,threaded=True)
Thread(target=server.serve_forever,daemon=True).start()
url='http://127.0.0.1:'+str(server.server_port)
pwd=secrets.token_urlsafe(16)
with sync_playwright() as w:
 b=w.chromium.launch(channel='chrome',headless=True,args=['--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream'])
 p=b.new_page(viewport={'width':1366,'height':850})
 p.set_default_timeout(6500)
 errors=[]
 p.on('console',lambda m:errors.append(m.type) if m.type=='error' else None)
 p.on('pageerror',lambda e:errors.append(type(e).__name__))
 p.on('response',lambda r:errors.append(r.status) if r.status>=400 else None)
 p.on('dialog',lambda d:d.accept())
 def click(name):p.get_by_role('button',name=name,exact=True).click()
 def login(role,uid):
  click(role)
  p.fill('[name=id]',uid)
  p.fill('[name=password]',pwd)
  p.locator('[type=submit]').click()
  p.wait_for_url(url+'/'+role.lower())
  assert 'Campus360' in p.title() and p.locator('header .brand').inner_text()=='Campus360'
 def logout():
  click('Sign out')
  p.wait_for_url(url+'/')
 def limit():return p.evaluate('document.documentElement.scrollWidth - window.innerWidth')
 def export():
  with p.expect_download() as e:click("Export CSV")
  print('csv lines',len(e.value.path().read_text(encoding='utf-8-sig').splitlines()))
 p.goto(url)
 print('chrome',b.version,p.title())
 for width in (1366,900,390):
  p.set_viewport_size({'width':width,'height':850})
  print('setup',width,limit(),p.locator('.brand:visible').first.inner_text())
 p.set_viewport_size({'width':1366,'height':850})
 p.fill('input[name=name]','Fictional Admin')
 p.fill('[name=id]','local')
 p.fill('[name=password]',pwd)
 p.locator('[type=submit]').click()
 p.wait_for_url(url+'/admin')
 print(p.title(),p.locator('header .brand').inner_text())
 for name,uid in [('Alpha','QA01'),('Beta','QA02'),('Teacher','T1')]:
  if uid=='T1':click('Faculty')
  click('+ Add faculty' if uid=='T1' else '+ Add student')
  p.fill('#account [name=uid]',uid)
  p.fill('#account [name=name]',name)
  p.fill('#account [name=password]',pwd)
  click('Save account')
  expect(p.locator('tbody')).to_contain_text(name)
 export()
 click('Students')
 expect(p.locator('tbody tr')).to_have_count(2)
 p.fill('#search [name=term]','beta')
 expect(p.locator('tbody tr')).to_have_count(1)
 export()
 click('Edit')
 p.fill('#account [name=cgpa]','0')
 click('Save account')
 expect(p.locator('tbody tr')).to_have_count(2)
 click('Activity')
 expect(p.locator('tbody')).to_contain_text('Updated student')
 logout()
 login('Faculty','T1')
 click('Live attendance')
 expect(p.locator('.live-dialog')).to_contain_text('No faces in view',timeout=15000)
 p.evaluate("window.checkStream=document.querySelector('.preview video').srcObject")
 click('Review register')
 expect(p.locator('.live-dialog')).to_have_count(0)
 assert not p.evaluate('window.checkStream.active')
 print('fake camera closed and unchanged',p.locator('td select').first.input_value()=='')
 click('All present')
 p.locator('td select').last.select_option('Absent')
 click('Save attendance')
 expect(p.locator('#notice')).to_contain_text('Saved 2')
 click('Reports')
 expect(p.locator('tbody tr')).to_have_count(2)
 p.check('.check input')
 expect(p.locator('tbody tr')).to_have_count(1)
 export()
 click('Beta')
 expect(p.locator('#details')).to_contain_text('Absent')
 p.keyboard.press("Escape")
 click('Marks')
 expect(p.locator('td input')).to_have_count(6)
 for i,x in enumerate(['0','17','78']): p.locator('td input').nth(i).fill(x)
 click('Save marks')
 expect(p.locator('#notice')).to_contain_text('Saved 1')
 export()
 click('AI Assistant')
 click('What are the average marks?')
 expect(p.locator('.conversation')).to_contain_text('95.0/140')
 click('My profile')
 expect(p.locator('#view')).to_contain_text('Teacher')
 logout()
 p.set_viewport_size({'width':390,'height':844})
 login('Student','QA01')
 expect(p.locator('#view')).to_contain_text('100.0%')
 print('mobile overview overflow',limit())
 click('Marks')
 expect(p.locator('td').nth(1)).to_have_text('0')
 export()
 click('Attendance')
 expect(p.locator('#view')).to_contain_text('Present')
 export()
 click('AI Assistant')
 p.fill('.composer input','What is my CD attendance?')
 click('Ask \u2192')
 expect(p.locator('.conversation')).to_contain_text('1/1 attended')
 click('Clear chat')
 expect(p.locator('.speech')).to_have_count(1)
 print('mobile chat overflow',limit())
 click('My profile')
 expect(p.locator('#view')).to_contain_text('Alpha')
 logout()
 print('UI errors',errors)
 b.close()
server.shutdown()
server.server_close()
tmp.cleanup()
'@ | .\.portal-venv\Scripts\python.exe -B -X utf8 -
```

</details>

<details>
<summary>L · SQLite timing and rounding fixture</summary>

```powershell
@'
import os, tempfile, pathlib, secrets
tmp=tempfile.TemporaryDirectory()
root=pathlib.Path(tmp.name)
os.environ.pop("PORTAL_MONGO_URI",None)
os.environ["PORTAL_DB"]=str(root/"audit.sqlite3")
os.environ["PORTAL_HTTPS"]="0"
os.environ["PORTAL_SECRET"]=secrets.token_hex(32)

from backend.app import app
from backend.accounts import SUBJECTS
from datetime import date,timedelta
from statistics import median
from time import perf_counter
c=app.test_client()
assert c.post('/setup',json=dict(name='Test Admin',id='admin',password=secrets.token_urlsafe(16))).status_code==200
store=app.config['STORE']
day=lambda i:(date.today()-timedelta(days=i)).isoformat()
def seed(db,n,b,days,subjects):
 for i in range(n):
  roll=b+str(i)
  db.save('students',dict(roll_no=roll,name='Test '+str(i),year='3rd Year',branch=b))
  for j in range(days):
   for subject in subjects:
    db.save('attendance',dict(roll_no=roll,subject=subject,date=day(j),status='Present' if j%4 else 'Absent'))
with store.open(True) as db:
 seed(db,60,'csbs',30,SUBJECTS)
 seed(db,1,'ds',503,['ML'])
 where,args=db._where('attendance',dict(roll_no=['csbs'+str(i) for i in range(60)]))
 print(db.conn.execute("EXPLAIN QUERY PLAN SELECT data FROM records WHERE "+where,args).fetchall())
read=lambda b:c.get('/attendance/section/3rd%20Year/'+b)
assert len(read('csbs').json)==60
times=[]
for _ in range(10):
 t=perf_counter()
 r=read('csbs')
 times.append(round((perf_counter()-t)*1000,2))
 assert r.status_code==200
print('report median/range ms, bytes',median(times),min(times),max(times),len(r.data))
v=read('ds').json[0]['subjects']['ML']
print('report',v,'filter',float(v[:-1])<75)
print([r for r in c.get('/attendance/student/ds0').json if r['total']])
tmp.cleanup()
'@ | .\.portal-venv\Scripts\python.exe -B -X utf8 -
```

</details>

<details>
<summary>L · Independent browser policy comparison and role checks</summary>

```powershell
@'
import os, tempfile, pathlib, secrets
tmp=tempfile.TemporaryDirectory()
root=pathlib.Path(tmp.name)
os.environ.pop("PORTAL_MONGO_URI",None)
os.environ["PORTAL_DB"]=str(root/"audit.sqlite3")
os.environ["PORTAL_HTTPS"]="0"
os.environ["PORTAL_SECRET"]=secrets.token_hex(32)
from backend.app import app
from werkzeug.serving import make_server
from threading import Thread
from playwright.sync_api import sync_playwright,expect
import logging
logging.getLogger("werkzeug").disabled=True
server=make_server('127.0.0.1',0,app,threaded=True)
Thread(target=server.serve_forever,daemon=True).start()
url='http://127.0.0.1:'+str(server.server_port)
pwd=secrets.token_urlsafe(16)
with sync_playwright() as w:
 b=w.chromium.launch(channel='chrome',headless=True,args=['--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream'])
 p=b.new_page(viewport={'width':1366,'height':850})
 p.set_default_timeout(6500)
 errors=[]
 p.on('console',lambda m:errors.append(m.type) if m.type=='error' else None)
 p.on('pageerror',lambda e:errors.append(type(e).__name__))
 p.on('response',lambda r:errors.append(r.status) if r.status>=400 else None)
 p.on('dialog',lambda d:d.accept())
 def click(name):p.get_by_role('button',name=name,exact=True).click()
 def login(role,uid):
  click(role)
  p.fill('[name=id]',uid)
  p.fill('[name=password]',pwd)
  p.locator('[type=submit]').click()
  p.wait_for_url(url+'/'+role.lower())
  assert 'Campus360' in p.title() and p.locator('header .brand').inner_text()=='Campus360'
 def logout():
  click('Sign out')
  p.wait_for_url(url+'/')
 def limit():return p.evaluate('document.documentElement.scrollWidth - window.innerWidth')
 def export():
  with p.expect_download() as e:click("Export CSV")
  print('csv lines',len(e.value.path().read_text(encoding='utf-8-sig').splitlines()))
 from datetime import date,timedelta
 from backend.intents import EXAMPLES
 print("phrases",sum(map(len,EXAMPLES.values())))
 admin=app.test_client()
 assert admin.post('/setup',json=dict(id='admin',password=pwd,name='Test Admin')).status_code==200
 for uid in ['T1','T2']:
  assert admin.post('/admin/faculty',json=dict(faculty_id=uid,name='Teacher',password=pwd)).status_code==200
 assert admin.post('/admin/students',json=dict(name='Fictional Learner',roll_no='QA01',branch='csbs',year='3rd Year',password=pwd)).status_code==200
 with app.config['STORE'].open(True) as db:
  for j in range(503):
   db.save('attendance',dict(roll_no='QA01',subject='ML',date=(date.today()-timedelta(days=j)).isoformat(),status='Present' if j%4 else 'Absent'))
 for role,uid in [('student','QA01'),('faculty','T1')]:
  c=app.test_client()
  data=dict(id=uid,role=role,password=pwd)
  if role=='student':
   assert c.post('/login',json=dict(data,branch='ds')).status_code==401
   assert c.post('/login',json=dict(data,branch='csbs')).status_code==200
  else:
   assert c.post('/login',json=data).status_code==200
   assert c.get('/faculty/data/T2').status_code==403
   assert c.get('/admin/students').status_code==403
   assert c.get('/debug/face').status_code==403
   assert c.get('/admin').status_code==403
   assert c.get('/subjects').headers['X-Frame-Options']=='DENY'
 print("auth checks pass")
 p.goto(url)
 login('Faculty','T1')
 click('Reports')
 expect(p.locator('tbody')).to_contain_text('75.0%')
 p.check('.check input')
 expect(p.locator('#view')).to_contain_text('No students below target.')
 click('AI Assistant')
 p.fill('.composer input','Who is below 75% in ML?')
 click('Ask →')
 expect(p.locator('.conversation')).to_contain_text('1 student–subject records below')
 print('report shows none, assistant shows one',errors)
 b.close()
server.shutdown()
server.server_close()
tmp.cleanup()
'@ | .\.portal-venv\Scripts\python.exe -B -X utf8 -
```

</details>

## 21. End-to-end workflow analysis

| Step | Institutional task | Result and broken connection |
|---:|---|---|
| 1 | Configure the institution | **Missing.** First administrator creation succeeds, with no college or affiliation configuration. |
| 2 | Create departments, programs, semesters and sections | **Partial.** Text and constants substitute for editable, linked masters. |
| 3 | Register students and staff | **Verified for individual accounts.** Bulk intake and status transitions are missing. |
| 4 | Allocate teachers to subjects and classes | **Missing.** A department string conveys no assignment restriction. |
| 5 | Configure the timetable | **Missing.** No periods, substitutions, closures or meeting identifier. |
| 6 | Select a scheduled class | **Partial.** A teacher manually chooses year, branch, subject and date. No scheduled class is selected. |
| 7 | Capture attendance | **Mixed.** Manual entry worked. Live preview and synthetic challenge logic ran. Positive classroom identification remains unverified. |
| 8 | Review recognition | **Partial.** Staff review suggestions and unresolved entries. No-face preview preserved blanks. A successful physical multi-person flow was not tested. |
| 9 | Confirm and store | **Broken for repeated periods.** Saving updates the daily key. Partial rows, optional versioning and no final lock weaken official submission. |
| 10 | View personal attendance | **Verified for the fixture.** Student saw 100% and the saved Present row. Unmarked sessions can still bias the result. |
| 11 | Review a class report | **Partial.** Instructor viewed rows and detail. A transfer misattributes past entries. |
| 12 | Admin and department oversight | **Partial.** Admin can open class reports and activity. No restricted department head role or register completion roll-up. |
| 13 | Correct attendance with audit trail | **Partial.** Replacement works. An aggregate count cannot reconstruct the old value, reviewer or reason. |
| 14 | Generate shortage reports | **Broken at the boundary.** Ordinary filtering and CSV worked. The 377/503 case disappears from the filtered list. There is no notification workflow. |

**Policy check.** For equal-weight recorded classes, present P and total T, the minimum consecutive classes needed for 75% is `max(0, 3T − 4P)`. Zero recorded classes produce a dash. For 377/503, 4P = 1508 and 3T = 1509, so one more attended class is required. Use the exact inequality for eligibility and round only for display. A complete policy must first define eligible held sessions, enrolment dates, excused and cancelled sessions, makeup classes, weighting and whether the rule applies by subject, program or term. Outstanding reviews belong in an exception queue. Never silently count an unknown face as absent.

## 22. Project branding changes

The official name is **Campus360 – Intelligent Campus Management Portal**. The short product name is **Campus360**. The following nine files were edited by targeted replacements. The final column shows the first ten hexadecimal characters of each pre-edit and post-edit SHA-256 hash for local traceability.

| File | Relevant lines | Display change | Before → after |
|---|---|---|---|
| `frontend/base.html` | 4, 6 | Application metadata and full browser title | `a5099d0f39` → `354fd70dce` |
| `frontend/index.html` | 6–7, 13 | Setup and sign-in brands, mobile wordmark and hero | `91dc426c3b` → `52439b5b7a` |
| `frontend/dashboard.html` | 10 | Shared dashboard header for all roles | `8d77ee896c` → `26ef5dc878` |
| `backend/app.py` | 1, 348 | Application description and console startup banner | `63a0f6887b` → `8bbdbda7de` |
| `backend/__init__.py` | 1 | Package description | `90c476ce18` → `be19ae58b8` |
| `model/__init__.py` | 1 | Offline tools description | `e01e6efd1f` → `ea840a1003` |
| `README.md` | 1, 3 | Official heading and introduction | `e9960a35f3` → `1c2453e83f` |
| `PROJECT_REPORT.md` | 1, 7, 15, 149 | Heading and product references in report prose | `25d0150cef` → `6b6a4ffaa5` |
| `Stop Portal.cmd` | 4 | Confirmation text only | `39785229ce` → `2a006ea2b0` |

The setup and sign-in pages share a template. Account registration is an administrator dialog inside the branded dashboard. No independent public registration page, sidebar, branded footer, package display manifest or stand-alone API documentation title was found. Existing generic notifications, neutral SVGs and role names need no renaming. The startup print and stop confirmation changed only in wording. The browser verified the title and common header in a fresh process.

Preserved `smart_portal` as the existing Mongo database name, the internal temporary-directory prefix, `PORTAL_*` keys, cookie names, filenames, routes, launch commands, model paths and collection names. No database conversion, feature removal, dependency installation or functional refactoring was performed. Existing server processes were left alone. An older running process may retain previous content until its normal restart and browser reload. The new audit file is additional to the nine branding edits.

## 23. Recommended final architecture

**Keep a modular Flask application.** Retain the existing Jinja shell, ES modules, academic calculations, adapters and local vision stack. Add a shared permission service that requires actor, action, assigned offering and allowed fields. Make each route delegate to the same academic and policy functions. Return exact counts, policy outcome and version to all readers. Keep the assistant read-only and route it through these same scoped services.

For development, use SQLite with normalized tables, foreign keys enabled per connection, versioned migrations and relational constraints. Preserve legacy import and adapter compatibility until migration is rehearsed. Choose one authoritative production database after testing real writer concurrency and recovery needs. A second service or distributed cache is unnecessary for local development. Keep transient capture state in one process for a small evaluation. Resolve worker affinity and coordinated limits before scaling that workload.

A shared installation requires a production WSGI host behind HTTPS, stable managed secrets, restricted data paths, minimal event logging, verified backups and health monitoring. Separate biometric references and optional inference access from ordinary profile queries. Support disabling capture without disrupting the manual register. Gate notifications on a finalized and reconciled session. Avoid a second source of academic truth in the camera, offline scripts or assistant.

## 24. Recommended final feature list

| Release area | Intended outcome |
|---|---|
| College configuration | College, departments, programs, terms, sections, subject offerings, calendar and timetable with assignment validation |
| Identity and people | Administrator, scoped department reviewer, faculty and student. Durable identifiers, admission preview, activation and archival |
| Attendance | Scheduled register, manual fallback, optional supervised recognition, explicit review, idempotent save, finalization and traceable corrections |
| Student services | Self-only attendance, history, exact shortage explanation, correction requests, published marks and accessible academic guidance |
| Assessment | Configurable components, pending versus zero, attempts, approved publication and term progress |
| Oversight | Completion, exception and shortage reports by authorized scope, minimal CSV downloads and controlled notices |
| Operations and privacy | Protected credentials and events, optional biometric permission and erasure, monitored deployment, migration and restore testing |

This scope centers on attendance and academic administration. Keep detailed finance, full learning management, hostel, transport and unrelated automation outside this release unless separately commissioned.

## 25. Prioritized improvement roadmap

| Sequence | Priority and accountable function | Deliverable and measurable exit condition |
|---|---|---|
| 0. Contain exposure | P0 · administration, security and operations | Restrict demonstrations to synthetic records. Confirm historical credential rotation and file permissions. Demonstrate a clean backup restore. Keep real biometrics off. |
| 1. Establish access boundaries | P0 · backend and registrar | Define minimal college, offering, enrolment and assignment IDs. Apply field and object permissions everywhere. Cross-class test matrix must deny unauthorized reads and writes including photos, exports and assistant. |
| 2. Repair the register | P0 · academics, database and QA | Introduce dated memberships, sessions, mandatory version checks, lock and revision events. Pass two-period, retry, partial, simultaneous-write, transfer, departure and 377/503 regression tests. Reconcile a migration dry run. |
| 3. Complete administration | P1 · registrar and academic leads | Configure terms, schedules, exceptions, cohort import, assessment attempts, role reviews and result release. Rehearse a full fictional term end to end. |
| 4. Establish pilot readiness | P0 gate before deployment · operations and privacy | Validate HTTPS, secret management, monitored recovery, minimum-data exports and signed access/retention decisions. Run load and accessibility tests on the target machine. Permit a limited manual pilot only after acceptance. |
| 5. Validate optional vision | P0 gate before any live biometric pilot · privacy lead, ML and QA | Approve participation and equivalent alternative, demonstrate deletion and access boundaries, set error limits and independently evaluate cameras and groups. Keep manual operation available if thresholds fail. |
| 6. Improve usability | P2–P3 · product and QA | Correct number parsing, unify report links, improve notices and pagination, retire approved aliases after consumer review. Reassess deferred modules using actual demand. |

These are recommendations. No phase has been implemented by this audit. The first approval request should cover access containment, a versioned data design and regression fixtures.

## 26. Deployment readiness assessment

| Context | Decision | Reason |
|---|---|---|
| Local fictional demonstration | **Suitable with supervision** | Temporary storage, browser flow, manual registration and academic calculations exercised. Use no private data. |
| Restricted manual college pilot | **Blocked** | Staff permissions, historical correctness, recovery and applied policy remain unresolved. |
| Biometric pilot | **Blocked independently** | No approved lifecycle or measured live accuracy, fairness or spoof resistance. |
| Shared production use | **No-go** | Above blockers plus absent production configuration, migration, monitoring and load evidence. |

### Evidence-weighted score

| Category | Maximum Score | Awarded | Justification |
|---|---:|---:|---|
| College management relevance | 15 | 12 | Accounts, attendance, results and student assistance address frequent needs. Department and curriculum governance are weak. |
| Functional completeness | 15 | 6 | An individual registration-to-student flow worked. No real class allocation, scheduled periods, controlled correction or term release. |
| Frontend quality | 10 | 7 | Shared shell, responsive samples, meaningful errors and successful browser interactions. Rounding defect, accessibility gaps and draft exports cost points. |
| Backend and API quality | 10 | 6 | Server role checks, typed validations and transactional batch tests passed. Scope, mandatory versions and contract consistency are incomplete. |
| Database design | 10 | 4 | Fixture persistence, unique identities, transactions and indexes work. No foreign keys, temporal memberships, period key or safe lifecycle. |
| AI/ML implementation | 10 | 6 | Active CPU model code, checksum and inference checks, challenge simulation and assistant calculations earned credit. No points for unmeasured biometric accuracy or attack resistance. |
| Security and privacy | 10 | 4 | Hashes, student isolation and cross-origin checks worked. Broad faculty rights, biometric exposure and incomplete records governance block rollout. |
| Testing and reliability | 10 | 6 | Twelve selected tests, browser and API checks plus defect reproduction. Portrait-dependent fixtures, missing recovery, concurrency and remote-store evidence remain. |
| Performance and optimization | 5 | 3 | Small frontend and acceptable isolated report sample. No workload target proven, serialized inference and unbounded history remain. |
| Documentation and maintainability | 5 | 3 | Useful setup, limitations and modular files. Mixed legacy environment, dependency reproducibility and migration documentation need work. |
| **Total** | **100** | **57** | **NEEDS SIGNIFICANT IMPROVEMENT** |

The score reflects observed behavior and inspectable design quality. Unexecuted integrations receive no operational credit. No numerical threshold overrides a P0 release blocker.

## 27. Known limitations and blockers

- No Git metadata was available to reconstruct earlier revisions or certify a clean diff. The review describes the local snapshot and the branding edits listed in §22.
- No real population, existing database content, stored biometric samples or external MongoDB connection was tested. No statement about their actual duplicates, orphan counts, prior credential rotation or operational performance can be made.
- Real classroom recognition, simultaneous physical participants, illumination, occlusion, accessible alternatives, live spoof tests and biometric revocation require a separately approved protocol.
- A clean-machine installation, CLI server shutdown, physical mobile devices, other browsers, accessibility certification, sustained load, multi-worker behavior, actual restore, security penetration test and dependency advisory audit remain unverified.
- Department structure, grading rules, attendance weights, jurisdiction, age mix, retention obligations and acceptance thresholds require institutional decisions. The fixed 75% and 140-point rules describe this implementation only.

## 28. Final project verdict

**NEEDS SIGNIFICANT IMPROVEMENT — 57/100.** Campus360 is a working local academic prototype. The first release decision depends on who may read a record, which class meeting it belongs to and how a reviewer can reconstruct it.

| Question | Answer |
|---|---|
| 1. Suitable for college management? | Suitable for a fictional demonstration. Unsuitable as the official college system today. |
| 2. Are existing features relevant? | Mostly yes. Individual registration, attendance, self-service, results and focused calculations have clear purposes. |
| 3. What should be removed? | Exclude the independent embedding export and legacy notebook/H5 experiment from ordinary distribution after approval. |
| 4. What should be modified? | Staff scope, field exposure, transfers, deletion, session identity, corrections, exact eligibility, consent, exports, grading and assistant parsing. |
| 5. What should be merged? | The roster read, photo and scan aliases, single-row marks contract and competing offline attendance flow. |
| 6. What essential features are missing? | The 20 ADD items in §12, chiefly institutional and term records, allocations, schedules, review, reporting, privacy and operations. |
| 7. Is AI attendance correctly integrated? | Partly. The review pipeline and local models are connected. Accurate, spoof-resistant multi-person operation and durable provenance remain unproven. |
| 8. Is the database architecture correct? | Adequate for a small daily demo. It cannot preserve institutional period, transfer and assessment history reliably. |
| 9. Is the application secure? | No for shared college use. Basic protections work, but authorization, biometric controls and auditability remain insufficient. |
| 10. Ready for real deployment? | No. Both real-record and biometric pilots are blocked. |
| 11. What should the scope be? | A single-college academic and attendance portal with governed optional vision, student services and a read-only academic assistant. |
| 12. What should happen next? | Obtain approval for scoped permissions, session and enrolment design, protected recovery and the failure cases in §9 before altering application behavior. |

**Audit boundary.** Branding and this report conclude the authorized work. All functional changes, removals, refactoring and architectural changes await approval.
