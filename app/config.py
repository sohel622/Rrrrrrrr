import os
from datetime import datetime, timezone
from pathlib import Path

APP_NAME = "Video Gallery"
APP_VERSION = "1.0.0"
BUILD_STAMP = "2026-12-12 13:50 UTC"

BASE_DIR = Path(__file__).resolve().parent.parent

MEDIA_ROOT = Path(os.getenv("MEDIA_ROOT") or BASE_DIR / "media")
VIDEO_DIR = MEDIA_ROOT / "videos"
DB_PATH = Path(os.getenv("DB_PATH") or BASE_DIR / "data" / "gallery.db")

TEMPLATES_DIR = BASE_DIR / "templates"
STATIC_DIR = BASE_DIR / "static"

MAX_UPLOAD_MB = int(os.getenv("MAX_UPLOAD_MB", "200"))
MAX_UPLOAD_BYTES = MAX_UPLOAD_MB * 1024 * 1024

ALLOWED_EXTENSIONS = {".mp4", ".m4v", ".webm", ".mov", ".ogv", ".mkv"}

PAGE_SIZE_DEFAULT = 12
PAGE_SIZE_MAX = 48


def ensure_dirs() -> None:
    """Create the folders the app writes to."""
    for path in (MEDIA_ROOT, VIDEO_DIR, DB_PATH.parent):
        path.mkdir(parents=True, exist_ok=True)


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")
