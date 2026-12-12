"""Small formatting helpers shared by the pages."""
from datetime import datetime


def human_size(num_bytes: int) -> str:
    size = float(num_bytes)
    for unit in ("B", "KB", "MB", "GB"):
        if size < 1024 or unit == "GB":
            if unit == "B":
                return f"{int(size)} B"
            return f"{size:.1f} {unit}"
        size /= 1024
    return f"{size:.1f} GB"


def human_date(iso_value: str) -> str:
    try:
        return datetime.fromisoformat(iso_value).strftime("%d %b %Y, %H:%M")
    except (TypeError, ValueError):
        return iso_value or ""


def page_window(page: int, pages: int, span: int = 2) -> list[int]:
    """Page numbers to show around the current page."""
    start = max(1, page - span)
    end = min(pages, page + span)
    return list(range(start, end + 1))
