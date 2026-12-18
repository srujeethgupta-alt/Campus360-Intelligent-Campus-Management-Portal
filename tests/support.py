"""Keep the application's import-time database away from real records."""
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch


# Each test subsequently creates its own database through the factory.
with TemporaryDirectory() as directory, patch.dict(
    os.environ, PORTAL_DB=str(Path(directory) / "bootstrap.sqlite3"),
    PORTAL_MONGO_URI="", PORTAL_HTTPS="0", PORTAL_SECRET=""
):
    from backend.app import create_app


PORTRAITS = tuple(
    Path(__file__).parent / "fixtures" / f"SAMPLE{i}.jpg" for i in range(1, 4)
)
