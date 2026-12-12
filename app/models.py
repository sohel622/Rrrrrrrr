"""Data access for the videos table."""
import sqlite3
from dataclasses import dataclass
from typing import Iterable, Optional

from . import config
from .database import connection


@dataclass(frozen=True)
class Video:
    id: int
    title: str
    description: str
    uploader: str
    filename: str
    original_name: str
    mime_type: str
    size_bytes: int
    views: int
    created_at: str

    @property
    def url(self) -> str:
        return f"/media/videos/{self.filename}"

    @classmethod
    def from_row(cls, row: sqlite3.Row) -> "Video":
        return cls(
            id=row["id"],
            title=row["title"],
            description=row["description"],
            uploader=row["uploader"],
            filename=row["filename"],
            original_name=row["original_name"],
            mime_type=row["mime_type"],
            size_bytes=row["size_bytes"],
            views=row["views"],
            created_at=row["created_at"],
        )


_SEARCH_CLAUSE = """
    (:q = '' OR title LIKE :like OR description LIKE :like OR uploader LIKE :like)
"""


def create_video(
    *,
    title: str,
    description: str,
    uploader: str,
    filename: str,
    original_name: str,
    mime_type: str,
    size_bytes: int,
) -> Video:
    with connection() as conn:
        cur = conn.execute(
            """
            INSERT INTO videos
                (title, description, uploader, filename, original_name,
                 mime_type, size_bytes, views, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, 0, ?)
            """,
            (
                title,
                description,
                uploader,
                filename,
                original_name,
                mime_type,
                size_bytes,
                config.now_iso(),
            ),
        )
        row = conn.execute(
            "SELECT * FROM videos WHERE id = ?", (cur.lastrowid,)
        ).fetchone()
    return Video.from_row(row)


def count_videos(q: str = "") -> int:
    with connection() as conn:
        row = conn.execute(
            f"SELECT COUNT(*) AS n FROM videos WHERE {_SEARCH_CLAUSE}",
            {"q": q.strip(), "like": f"%{q.strip()}%"},
        ).fetchone()
    return int(row["n"])


def list_videos(q: str = "", limit: int = 12, offset: int = 0) -> list[Video]:
    with connection() as conn:
        rows: Iterable[sqlite3.Row] = conn.execute(
            f"""
            SELECT * FROM videos
            WHERE {_SEARCH_CLAUSE}
            ORDER BY created_at DESC, id DESC
            LIMIT :limit OFFSET :offset
            """,
            {
                "q": q.strip(),
                "like": f"%{q.strip()}%",
                "limit": limit,
                "offset": offset,
            },
        ).fetchall()
    return [Video.from_row(row) for row in rows]


def get_video(video_id: int) -> Optional[Video]:
    with connection() as conn:
        row = conn.execute("SELECT * FROM videos WHERE id = ?", (video_id,)).fetchone()
    return Video.from_row(row) if row else None


def increment_views(video_id: int) -> Optional[Video]:
    with connection() as conn:
        conn.execute("UPDATE videos SET views = views + 1 WHERE id = ?", (video_id,))
        row = conn.execute("SELECT * FROM videos WHERE id = ?", (video_id,)).fetchone()
    return Video.from_row(row) if row else None
