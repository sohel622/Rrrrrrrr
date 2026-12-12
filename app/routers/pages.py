"""HTML pages: gallery, watch page and upload form."""
import math

from fastapi import APIRouter, HTTPException, Query, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from .. import config, models
from ..utils import human_date, human_size, page_window

router = APIRouter()

templates = Jinja2Templates(directory=str(config.TEMPLATES_DIR))
templates.env.filters["filesize"] = human_size
templates.env.filters["friendly_date"] = human_date
templates.env.globals.update(
    app_name=config.APP_NAME,
    app_version=config.APP_VERSION,
    build_stamp=config.BUILD_STAMP,
    max_upload_mb=config.MAX_UPLOAD_MB,
)


@router.get("/", response_class=HTMLResponse)
def gallery(
    request: Request,
    q: str = Query("", max_length=100),
    page: int = Query(1, ge=1),
) -> HTMLResponse:
    page_size = config.PAGE_SIZE_DEFAULT
    total = models.count_videos(q)
    pages = max(1, math.ceil(total / page_size))
    current = min(page, pages)
    videos = models.list_videos(q=q, limit=page_size, offset=(current - 1) * page_size)
    return templates.TemplateResponse(
        request,
        "index.html",
        {
            "videos": videos,
            "q": q,
            "page": current,
            "pages": pages,
            "total": total,
            "page_numbers": page_window(current, pages),
            "active": "gallery",
        },
    )


@router.get("/upload", response_class=HTMLResponse)
def upload_page(request: Request) -> HTMLResponse:
    return templates.TemplateResponse(
        request,
        "upload.html",
        {"active": "upload"},
    )


@router.get("/v/{video_id}", response_class=HTMLResponse)
def watch_page(request: Request, video_id: int) -> HTMLResponse:
    video = models.increment_views(video_id)
    if video is None:
        raise HTTPException(status_code=404, detail="Video not found")
    related = [v for v in models.list_videos(limit=7) if v.id != video.id][:6]
    return templates.TemplateResponse(
        request,
        "watch.html",
        {"video": video, "related": related, "active": "gallery"},
    )
