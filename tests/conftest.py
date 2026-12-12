"""Test fixtures: an isolated database and media folder for every test."""
import os
import shutil
import tempfile

import pytest

_TMP_ROOT = tempfile.mkdtemp(prefix="gallery-tests-")
os.environ["MEDIA_ROOT"] = os.path.join(_TMP_ROOT, "media")
os.environ["DB_PATH"] = os.path.join(_TMP_ROOT, "data", "gallery.db")

from fastapi.testclient import TestClient  # noqa: E402

from app import config  # noqa: E402
from app.main import create_app  # noqa: E402


@pytest.fixture()
def client():
    # Fresh database and media folder for each test.
    if config.DB_PATH.exists():
        config.DB_PATH.unlink()
    for suffix in ("-wal", "-shm"):
        side = config.DB_PATH.with_name(config.DB_PATH.name + suffix)
        side.unlink(missing_ok=True)
    shutil.rmtree(config.MEDIA_ROOT, ignore_errors=True)

    app = create_app()
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture()
def sample_video():
    """A few bytes with a valid extension; the API only checks type and size."""
    return ("clip.mp4", b"\x00\x00\x00\x18ftypmp42" + b"\x00" * 2048, "video/mp4")
