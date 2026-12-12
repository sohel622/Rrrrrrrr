"""JSON API: list, search and upload videos."""
import math

from fastapi import APIRouter, File, Form, HTTPException, Query, UploadFile

from .. import config, models, storage
from ..schemas import VideoListOut, VideoOut

router = APIRouter(prefix="/api", tags=["videos"])


@router.get("/videos", response_model=VideoListOut)
def list_videos(
    q: str = Query("", max_length=100, description="Search in title, description and uploader"),
    page: int = Query(1, ge=1),
    page_size: int = Query(config.PAGE_SIZE_DEFAULT, ge=1, le=config.PAGE_SIZE_MAX),
) -> VideoListOut:
    total = models.count_videos(q)
    pages = max(1, math.ceil(total / page_size))
    page = min(page, pages)
    items = models.list_videos(q=q, limit=page_size, offset=(page - 1) * page_size)
    return VideoListOut(
        total=total,
        page=page,
        page_size=page_size,
        pages=pages,
        items=[VideoOut.from_video(video) for video in items],
    )


@router.post("/videos", response_model=VideoOut, status_code=201)
def upload_video(
    file: UploadFile = File(..., description="The video file"),
    title: str = Form(..., max_length=120),
    description: str = Form("", max_length=2000),
    uploader: str = Form("", max_length=60),
) -> VideoOut:
    clean_title = title.strip()
    if not clean_title:
        raise HTTPException(status_code=422, detail="A title is required")

    stored_name, mime_type, size_bytes = storage.save_video(file)

    video = models.create_video(
        title=clean_title,
        description=description.strip(),
        uploader=uploader.strip() or "Anonymous",
        filename=stored_name,
        original_name=file.filename or stored_name,
        mime_type=mime_type,
        size_bytes=size_bytes,
    )
    return VideoOut.from_video(video)


@router.get("/videos/{video_id}", response_model=VideoOut)
def get_video(video_id: int) -> VideoOut:
    video = models.get_video(video_id)
    if video is None:
        raise HTTPException(status_code=404, detail="Video not found")
    return VideoOut.from_video(video)
