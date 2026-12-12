# Video Gallery

A small video gallery: anyone can upload a video, browse the grid, search it, and
watch it in a built-in player. FastAPI backend, server-rendered pages, SQLite for
the metadata and plain files on disk for the videos.

## Features

- Upload MP4 / M4V / WebM / MOV / OGV / MKV files with a title, description and name.
- Gallery grid with search (title, description, uploader) and pagination.
- Watch page with an HTML5 player, view counter and related videos.
- JSON API alongside the pages.
- Streaming upload with a size limit, extension check and empty-file check.
- Modular layout: config, database, models, schemas, storage, utils, routers.

## Project layout

```
app/
  config.py        settings, paths, limits
  database.py      SQLite connection and schema
  models.py        video queries
  schemas.py       API response models
  storage.py       writing uploads to disk
  utils.py         size/date formatting helpers
  main.py          app factory, static mounts, health check
  routers/
    api.py         /api/videos endpoints
    pages.py       gallery, upload and watch pages
templates/         Jinja2 templates
static/            CSS and JavaScript
tests/             pytest suite
run.py             development server
```

## Run it

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python run.py
```

Open http://127.0.0.1:8000

## API

| Method | Path                | Purpose                          |
|--------|---------------------|----------------------------------|
| GET    | `/api/videos`       | List/search videos (`q`, `page`, `page_size`) |
| POST   | `/api/videos`       | Upload (`file`, `title`, `description`, `uploader`) |
| GET    | `/api/videos/{id}`  | One video                        |
| GET    | `/healthz`          | Health and build stamp           |

## Settings

| Variable        | Default        | Meaning                    |
|-----------------|----------------|----------------------------|
| `MEDIA_ROOT`    | `./media`      | Where video files are kept |
| `DB_PATH`       | `./data/gallery.db` | SQLite file           |
| `MAX_UPLOAD_MB` | `200`          | Upload size limit          |

## Android app and APK

`android/` holds an offline Android app with its own bundled video list. It is built
by GitHub Actions — no Android SDK needed on your machine.

1. Open the repo's **Actions** tab → **Build Android APK** → **Run workflow**.
2. When it finishes, download the **video-gallery-apk** artifact and install
   `app-debug.apk` on the phone.

To add a clip: put the MP4 in `android/app/src/main/assets/videos/`, add an entry to
`android/app/src/main/assets/videos.json`, then push. See `android/README.md`.

## Tests

```bash
pip install -r requirements-dev.txt
pytest -q
```
