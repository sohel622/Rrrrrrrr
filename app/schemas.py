"""Request/response models for the JSON API."""
from pydantic import BaseModel, Field

from .models import Video


class VideoOut(BaseModel):
    id: int
    title: str
    description: str
    uploader: str
    url: str
    mime_type: str
    size_bytes: int
    views: int
    created_at: str

    @classmethod
    def from_video(cls, video: Video) -> "VideoOut":
        return cls(
            id=video.id,
            title=video.title,
            description=video.description,
            uploader=video.uploader,
            url=video.url,
            mime_type=video.mime_type,
            size_bytes=video.size_bytes,
            views=video.views,
            created_at=video.created_at,
        )


class VideoListOut(BaseModel):
    total: int
    page: int
    page_size: int
    pages: int
    items: list[VideoOut] = Field(default_factory=list)
