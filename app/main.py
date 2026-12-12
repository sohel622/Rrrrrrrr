"""Application factory and entrypoint wiring."""
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from . import config, database
from .routers import api, pages


def create_app() -> FastAPI:
    config.ensure_dirs()
    database.init_db()

    app = FastAPI(
        title=config.APP_NAME,
        version=config.APP_VERSION,
        description="Upload videos and watch them in a shared gallery.",
    )

    app.mount("/static", StaticFiles(directory=str(config.STATIC_DIR)), name="static")
    app.mount("/media", StaticFiles(directory=str(config.MEDIA_ROOT)), name="media")

    app.include_router(api.router)
    app.include_router(pages.router)

    @app.get("/healthz", tags=["meta"])
    def healthz() -> dict:
        return {"status": "ok", "version": config.APP_VERSION, "build": config.BUILD_STAMP}

    return app


app = create_app()
