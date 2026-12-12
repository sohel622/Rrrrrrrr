"""Writing uploaded files to disk with size and type checks."""
import uuid
from pathlib import Path
from typing import Tuple

from fastapi import HTTPException, UploadFile

from . import config

CHUNK_SIZE = 1024 * 1024

MIME_BY_EXT = {
    ".mp4": "video/mp4",
    ".m4v": "video/mp4",
    ".webm": "video/webm",
    ".mov": "video/quicktime",
    ".ogv": "video/ogg",
    ".mkv": "video/x-matroska",
}


def extension_of(filename: str | None) -> str:
    return Path(filename or "").suffix.lower()


def validate_extension(filename: str | None) -> str:
    ext = extension_of(filename)
    if ext not in config.ALLOWED_EXTENSIONS:
        allowed = ", ".join(sorted(config.ALLOWED_EXTENSIONS))
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type '{ext or filename}'. Allowed types: {allowed}",
        )
    return ext


def save_video(upload: UploadFile) -> Tuple[str, str, int]:
    """Stream an upload to disk. Returns (stored filename, mime type, size)."""
    ext = validate_extension(upload.filename)
    stored_name = f"{uuid.uuid4().hex}{ext}"
    destination = config.VIDEO_DIR / stored_name
    config.VIDEO_DIR.mkdir(parents=True, exist_ok=True)

    size = 0
    try:
        with destination.open("wb") as out:
            while True:
                chunk = upload.file.read(CHUNK_SIZE)
                if not chunk:
                    break
                size += len(chunk)
                if size > config.MAX_UPLOAD_BYTES:
                    raise HTTPException(
                        status_code=413,
                        detail=f"File is larger than the {config.MAX_UPLOAD_MB} MB limit",
                    )
                out.write(chunk)
    except HTTPException:
        destination.unlink(missing_ok=True)
        raise
    except OSError as exc:
        destination.unlink(missing_ok=True)
        raise HTTPException(status_code=500, detail=f"Could not save the file: {exc}") from exc

    if size == 0:
        destination.unlink(missing_ok=True)
        raise HTTPException(status_code=400, detail="The uploaded file is empty")

    return stored_name, MIME_BY_EXT[ext], size


def remove_video(filename: str) -> None:
    (config.VIDEO_DIR / filename).unlink(missing_ok=True)
