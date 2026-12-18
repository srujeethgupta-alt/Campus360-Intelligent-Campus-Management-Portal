# Campus360 cleanup and verification report

**18 December 2026 · Campus360 – Intelligent Campus Management Portal**

## Cleanup ledger

The initial filesystem inventory covered 25,005 files and 2,883 directories below the project root, totaling 1,504,569,881 logical bytes. Git metadata is excluded throughout. I recorded the following paths before removal. The only upstream tracked file was README.md. Generated outputs had no upstream counterpart, were ignored locally and had no runtime dependency. The pre-existing workspace had no Git history for other user modifications.

| File | Reason for removal | Bytes |
|---|---|---:|
| `.test-output/admin.png` | Generated Playwright output from an earlier run. No application reference. | 56773 |
| `.test-output/assistant-mobile.png` | Generated Playwright output from an earlier run. No application reference. | 66771 |
| `.test-output/assistant.png` | Generated Playwright output from an earlier run. No application reference. | 85882 |
| `.test-output/failure.png` | Generated Playwright output from an earlier run. No application reference. | 47317 |
| `.test-output/live.png` | Generated Playwright output from an earlier run. No application reference. | 72556 |
| `.test-output/login.png` | Generated Playwright output from an earlier run. No application reference. | 91678 |
| `.test-output/mobile.png` | Generated Playwright output from an earlier run. No application reference. | 65343 |
| `.test-output/reports.png` | Generated Playwright output from an earlier run. No application reference. | 56298 |
| `.test-output/setup.png` | Generated Playwright output from an earlier run. No application reference. | 90390 |
| `backend/__pycache__/__init__.cpython-314.pyc` | Regenerated Python bytecode with corresponding source present. | 153 |
| `backend/__pycache__/academics.cpython-314.pyc` | Regenerated Python bytecode with corresponding source present. | 13150 |
| `backend/__pycache__/accounts.cpython-314.pyc` | Regenerated Python bytecode with corresponding source present. | 6862 |
| `backend/__pycache__/app.cpython-314.pyc` | Regenerated Python bytecode with corresponding source present. | 28078 |
| `backend/__pycache__/assistant.cpython-314.pyc` | Regenerated Python bytecode with corresponding source present. | 22845 |
| `backend/__pycache__/database_setup.cpython-314.pyc` | Regenerated Python bytecode with corresponding source present. | 3660 |
| `backend/__pycache__/fetch_models.cpython-314.pyc` | Regenerated Python bytecode with corresponding source present. | 4078 |
| `backend/__pycache__/import_datasets.cpython-314.pyc` | Regenerated Python bytecode with corresponding source present. | 7001 |
| `backend/__pycache__/intents.cpython-314.pyc` | Regenerated Python bytecode with corresponding source present. | 8236 |
| `backend/__pycache__/live.cpython-314.pyc` | Regenerated Python bytecode with corresponding source present. | 9128 |
| `backend/__pycache__/predict_single.cpython-314.pyc` | Regenerated Python bytecode with corresponding source present. | 1169 |
| `backend/__pycache__/storage.cpython-314.pyc` | Regenerated Python bytecode with corresponding source present. | 9750 |
| `backend/__pycache__/test_face_detection.cpython-314.pyc` | Regenerated Python bytecode with corresponding source present. | 1401 |
| `backend/__pycache__/vision.cpython-314.pyc` | Regenerated Python bytecode with corresponding source present. | 9621 |
| `model/__pycache__/__init__.cpython-314.pyc` | Regenerated Python bytecode with corresponding source present. | 178 |
| `model/__pycache__/attendance.cpython-314.pyc` | Regenerated Python bytecode with corresponding source present. | 2209 |
| `model/__pycache__/predict_face.cpython-314.pyc` | Regenerated Python bytecode with corresponding source present. | 3984 |
| `model/__pycache__/train_model.cpython-314.pyc` | Regenerated Python bytecode with corresponding source present. | 1790 |
| `tests/__pycache__/__init__.cpython-314.pyc` | Regenerated Python bytecode with corresponding source present. | 164 |
| `tests/__pycache__/browser.cpython-314.pyc` | Regenerated Python bytecode with corresponding source present. | 14101 |
| `tests/__pycache__/test_live_and_assistant.cpython-314.pyc` | Regenerated Python bytecode with corresponding source present. | 16670 |
| `tests/__pycache__/test_portal.cpython-314.pyc` | Regenerated Python bytecode with corresponding source present. | 18214 |

Removed directories are `backend/__pycache__/`, `model/__pycache__/`, `tests/__pycache__/` and `.test-output/` after removing their listed generated contents, plus `face_recognition/` and `requirements.txt/`. The last two were empty, unreferenced placeholders. The working requirements file is `backend/requirements.txt`.

## Resulting structure and size

The published tree retains `backend/`, `frontend/`, `model/`, `tests/` and `docs/`, the launchers and the root documentation. Three licensed runtime ONNX models remain included. Private data, virtual environments, old experiments and generated artifacts remain excluded locally.

The original workspace contained 1,504,569,881 logical bytes before cleanup. The 57 reviewed publication files totaled 51,530,715 bytes before this report update. These are different scopes. Most of the difference comes from local environments and private artifacts retained on disk. The cleanup removed 31 generated files totaling 815,450 bytes and six directories. Browser verification may regenerate ignored screenshots.

## Verification

Before cleanup, 12 selected tests passed using isolated records. After cleanup, 13 of 15 tests passed and two optional portrait tests skipped because approved fixtures were unavailable. A separate copy of the 57 staged files produced the same result. All six JavaScript syntax checks, dependency consistency, SQLite connectivity, API smoke checks, three model digest checks and CPU blank-input inference passed. The Chrome workflow passed using a simulated camera and fictional accounts.

The frontend uses native modules and has no separate compilation step. MongoDB connectivity and physical classroom recognition remain unverified. The existing faculty scope, record deletion and attendance history limitations remain documented in the project audit.

## Retained local files and manual review

The ignore rules exclude environment secrets, local databases, student photographs, attendance exports, embeddings, private datasets, backups, machine-specific environments and unused model formats. The example environment file contains placeholders. The optional legacy importer, offline tools and older local environments remain available locally for compatibility. Legacy notebooks, checkpoints and bundled runtimes should be reviewed privately before any future distribution.

The original repository had no local Git metadata. The existing remote README commit was preserved as the parent of the publication commit. A review of the staged paths and remote history found no private datasets or credentials. One upstream model license contains its publisher's contact address. The original license was retained.
