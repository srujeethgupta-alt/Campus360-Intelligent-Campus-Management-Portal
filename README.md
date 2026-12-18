# Campus360 – Intelligent Campus Management Portal

[GitHub repository](https://github.com/srujeethgupta-alt/Campus360-Intelligent-Campus-Management-Portal) · [Technical report](PROJECT_REPORT.md) · [Project audit](docs/CAMPUS360_PROJECT_AUDIT_REPORT.md) · [Cleanup report](docs/PROJECT_CLEANUP_REPORT.md)

Campus360 is a local college attendance and academic records prototype. Its objectives are to reduce repetitive register entry, keep teachers responsible for attendance decisions and help students understand their own results. Start with the fictional demo. **Real student records and biometric use require additional security and institutional review.**

## Implemented features

- Administrators create, search and update student and faculty accounts, maintain optional portraits and review recent activity.
- Faculty review attendance manually or with live face suggestions, enter marks and export filtered class reports.
- Students review their own history, marks and profile. A local academic assistant answers questions about saved records, targets and revision plans.

## Architecture and project structure

The browser loads Jinja templates, CSS and JavaScript modules from the same Flask application that handles session authentication and JSON requests. Python services read a local SQLite file or an explicitly configured MongoDB replica set. OpenCV runs the three pretrained vision models on the server. The assistant uses NumPy and local calculations. No external AI service is required.

| Path | Contents |
|---|---|
| [frontend/](frontend/) | Shared templates, role dashboards, styles, ES modules and SVGs |
| [backend/](backend/) | Flask routes, accounts, academic records, database adapters, face processing and assistant |
| [model/](model/) | YuNet, SFace and Anti-Spoof-MN3 ONNX weights, their licenses and optional offline tools |
| [tests/](tests/) | Isolated unittest checks and a Chrome walkthrough using Playwright |
| [docs/](docs/) | Audit and cleanup findings, including known defects |

## Start on this computer

- Double-click **Start Portal.cmd** for the permanent portal at http://127.0.0.1:5000/. On first use, choose an administrator username and password. The default database starts empty. No default password is shipped.
- Double-click **Try Demo.cmd** for a separate copy at http://127.0.0.1:5050/. Select a role and choose **Explore as…**. Its six student records and two faculty records are fictional. The demo discards changes on shutdown. Avoid entering real data in this mode.
- For the background servers started during setup, double-click **Stop Portal.cmd** to close them. For foreground sessions, leave the terminal open while using the portal. Press Ctrl+C there to stop it. If already running, use the address above. To use a different port, run `python backend/app.py --port 5051`.

The launchers prefer `.portal-venv` and otherwise use Python on PATH. Create your own environment using **backend/requirements.txt**.

## Fresh installation

Use Git and Python 3.11 or newer on Windows. In PowerShell, skip the first two commands if you already opened the repository root.

```powershell
git clone https://github.com/srujeethgupta-alt/Campus360-Intelligent-Campus-Management-Portal.git
cd Campus360-Intelligent-Campus-Management-Portal
python -m venv .portal-venv
.\.portal-venv\Scripts\python.exe -m pip install -r backend/requirements.txt
.\.portal-venv\Scripts\python.exe backend/app.py --open
```

This one command starts the backend and opens the frontend. The UI needs no npm install or build step. Open the local URL printed in the terminal instead of opening an HTML file directly. For the disposable demo, use `Try Demo.cmd` after installation.

The project includes the OpenCV and Open Model Zoo models and their licenses. To restore missing model files, run `.\.portal-venv\Scripts\python.exe backend/fetch_models.py`. The downloader checks the files against the upstream SHA-256 and SHA-384 digests.

## Environment configuration

The local demo requires no credentials. [The example file](.env.example) documents available variables. Set them in the launching shell or a service's secure settings. The server does not automatically load an environment file.

| Variable | Default and purpose |
|---|---|
| `PORTAL_DB` | Local SQLite path, defaulting to `backend/instance/portal.sqlite3` |
| `PORTAL_SECRET` | Random signing key on each start. Use a private, stable random secret for a managed service. |
| `PORTAL_MONGO_URI` | Empty selects SQLite. A configured URI takes precedence over the file database. |
| `PORTAL_HTTPS` | Set to `1` only behind HTTPS to mark the session cookie Secure. This setting does not install TLS. |

## Everyday use

1. In **Admin → Students** and **Faculty**, add accounts with individual passwords of at least eight characters. Share credentials privately. A blank password on an edit keeps the existing password. Click the account name in the header to change your own password. Deleting a student permanently removes their photo, marks and attendance.
2. For optional camera attendance, add one clear, approved portrait per student. Upload a JPEG, PNG or WebP up to 6 MB and 16 megapixels or capture one with the camera. The server stores a JPEG and a face embedding with the profile. Removing the photo removes both.
3. In **Attendance**, choose year, branch, subject and date. Existing entries are restored. Use the dropdowns, bulk controls or **Live attendance**. **Check photo** only displays potential matches for reference. It leaves the register unchanged. Check entries, correct mistakes and click **Save attendance**. Unmarked students stay unchanged unless you explicitly mark them absent. There is one record per student, subject and calendar day.
4. In **Marks**, the two internal assessments are out of 20 each and the external assessment is out of 100. Blank means pending. Zero is a real score. Complete results are shown out of 140. Conflicting class edits require reloading.
5. **Reports** shows section attendance. Select a name for the student's details, history and marks. The 75% filter excludes subjects with no classes. Students see how many consecutive classes they need to reach 75%, assuming they attend each one. Use **Export CSV** for a spreadsheet copy. Exports may contain private information.
6. In **Activity**, administrators can review the last 100 account and academic changes. Staff can access all sections, as in the original project. The current subjects and branches are defined in `backend/accounts.py`.

## Storage and existing records

SQLite data is in `backend/instance/portal.sqlite3`. Stop the server and copy this file to a secure location for backup. Restore with the server stopped. The file contains sensitive academic and biometric information. Restrict access to the folder. To select another local file, set `PORTAL_DB` before startup.

The old embedded cloud password must be rotated. The app never contacts MongoDB by default. To use the existing `smart_portal` database, configure `PORTAL_MONGO_URI` in the server environment using a new credential. Use a replica set that supports transactions. Back up the database first. The adapter creates unique indexes on account IDs, marks and attendance keys. Resolve existing duplicates before connecting. A successful legacy sign-in replaces the plaintext password with a hash. Reset any previously exposed account passwords. For a new MongoDB database, initialize the first admin with `python -m backend.database_setup`. This command refuses to replace an existing admin.

For local imports, first create each student account with the matching roll number. With permission to use the supplied photos, preview with `python -m backend.import_datasets`. Add `--apply` to save. Existing portraits and attendance entries are skipped. Default sources are `backend/dataset/CSBS`, `dataset/3-CSBS` and `model/attendance.csv`. To select other files use `--photos PATH --csv PATH`. The CSV takes Roll Number, Time (ISO date or timestamp), Status and optional Subject. Missing subjects use General unless you specify `--subject ML` or another configured subject.

## Live multi-face attendance

1. Use an administrator or faculty account. Open **Attendance → Live attendance**, select Allow in the browser and look straight into the camera. The demo starts with fictional students and no enrolled portraits, so the camera initially runs in preview mode. An admin can enroll an approved test portrait under **Students → Edit**. Older imported profiles without embeddings can be re-enrolled by uploading the portrait again.
2. Each enrolled person should follow their own on-screen arrow by slowly turning their head, then face forward again. Stay in frame and use even lighting. The preview is mirrored. If faces are too small, move closer or scan smaller groups. The detector processes up to 32 faces per frame. Processing speed depends on the CPU and group size.
3. The **Checked this session** list only adds a person once. Choose **Review register** to release the camera. Live matches fill unmarked entries only. Resolve any conflicting absences manually. No attendance is committed until staff save the register.

The [Anti-Spoof-MN3 network](https://github.com/openvinotoolkit/open_model_zoo/tree/master/models/public/anti-spoof-mn3) is a pretrained MobileNetV3 model trained on CelebA-Spoof. The original [MIT license](https://github.com/kprokofi/light-weight-face-anti-spoofing/blob/master/LICENSE) is included in `model/anti-spoof-mn3.LICENSE`. No student data is required to train this model. The server evaluates a 128 × 128 RGB crop, requires a live score of at least 0.65 and tracks a randomly chosen head turn followed by a return to center for each identity. Cropped, small, ambiguous, duplicate and uncertain detections cannot complete the challenge. Challenges expire after 20 seconds or a gap longer than four seconds. Idle scan sessions expire after 90 seconds. In-memory scan state requires a single server process or sticky routing.

Treat results as suggestions. The thresholds are uncalibrated on your camera. Lighting, pose, glasses and image quality can affect results. This is a supervised classroom aid with no guarantee against replay, manipulated video or virtual camera input. Provide a manual option. Test with consenting volunteers, printed photos and screen replays under classroom conditions before relying on it. Never use a failed check alone to mark someone absent.

## AI academic assistant

Open **AI Assistant** on any dashboard. Students can ask “How many ML classes can I miss?”, “What if I attend 3 more ML classes?”, “What external mark do I need for 85% in ML?”, “Show my attendance for the last 30 days” or “Make a 7-day study plan”. Ask “What about CN?” to switch subjects. Staff select a year and branch to ask “Who is below 75% attendance?” or “Who has pending marks in ML?” Changing class resets the conversation.

The assistant trains a small local supervised intent classifier on the example phrases in `backend/intents.py`. It uses TF-IDF word and character features with ridge regression. Read-only Python functions calculate answers from authorized saved records. Student queries always use the signed-in roll number. No external AI service, API key or downloaded training corpus is required. Chats are temporary. This focused assistant can misinterpret unfamiliar phrases. It does not know assignment due dates, exam timetables or general course material. Study plans are suggested routines, not official schedules.

## Face recognition and offline tools

The portal uses [OpenCV YuNet](https://github.com/opencv/opencv_zoo/tree/main/models/face_detection_yunet) and [SFace](https://github.com/opencv/opencv_zoo/tree/main/models/face_recognition_sface) locally, with aligned faces and cosine similarity. It rejects scores below 0.45 and near ties within 0.06. Scan frames are processed in memory. Webcam access requires localhost or HTTPS. Liveness applies to the portal's **Live attendance** mode only. The standalone scripts and imported CSV records do not verify liveness.

Legacy experiments, private datasets and attendance CSVs are excluded from Git. The application does not depend on TensorFlow or a hard-coded list of identities. Offline tools that compare faces require your own authorized reference material in a private folder. By default they look in `dataset/3-CSBS`. Run the following from the root.

- `python backend/test_face_detection.py IMAGE` counts faces.
- `python backend/predict_single.py IMAGE` compares a photo with the local reference folder.
- `python model/train_model.py` checks the reference portraits. Optional `--output FILE.npz` saves sensitive embeddings to a new file.
- `python model/predict_face.py` opens a webcam preview. `python model/attendance.py` adds manual confirmation with Space and writes the offline CSV once per roll per day. Q closes the camera. Import CSV entries separately.

## Verification

Run from the repository root. The browser test requires installed Google Chrome.

```powershell
.\.portal-venv\Scripts\python.exe -m pip install -r tests/requirements.txt
.\.portal-venv\Scripts\python.exe -m pip check
.\.portal-venv\Scripts\python.exe -m unittest discover -s tests -t . -v
.\.portal-venv\Scripts\python.exe -m tests.browser
```

Tests use temporary SQLite files and fictional accounts. The CPU smoke test verifies all three model digests and runs blank-input inference. Two optional portrait integration checks skip without local, approved non-student samples in `tests/fixtures/SAMPLE1.jpg`, `SAMPLE2.jpg` and `SAMPLE3.jpg`. Use distinct clear portraits with known expected spoof-check outcomes. Keep these files private. The browser test uses a fake camera, mocks the successful live transition and simulates the photo result when the first fixture is absent. It writes local screenshots to `.test-output/`. Neither mocks nor blank inputs establish recognition accuracy.

## Known limitations and deployment

- Faculty permissions currently cover all classes and expose more student information than needed. Account deletion can remove academic history. Avoid shared use with real records.
- A student, subject and date identify a single record. Multiple periods can overwrite one another. Branch changes can move historical results between reports. The shortage filter can misclassify rates very close to 75% due to rounding.
- Camera thresholds lack a classroom evaluation, biometric storage needs additional protections and live scan state is local to one process. Use manual attendance if verification is uncertain.
- The assistant has a limited vocabulary. Enter plan durations as digits. See the [audit](docs/CAMPUS360_PROJECT_AUDIT_REPORT.md) for deployment blockers.

The included server listens only on 127.0.0.1. For shared hosting use a production WSGI server with `backend.app:app`, HTTPS, a strong stable `PORTAL_SECRET`, `PORTAL_HTTPS=1` and appropriate network access controls. The random default signing key invalidates sessions on restart. Before wider deployment, review faculty access, retention, consent, backups and local requirements for student data.

