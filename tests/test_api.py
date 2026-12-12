"""API and page tests."""
from app import config


def upload(client, sample_video, title="First clip", **extra):
    name, payload, mime = sample_video
    data = {"title": title, "description": "A short test clip", "uploader": "Sohel"}
    data.update(extra)
    return client.post(
        "/api/videos",
        files={"file": (name, payload, mime)},
        data=data,
    )


def test_health(client):
    response = client.get("/healthz")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_gallery_page_is_empty_at_first(client):
    response = client.get("/")
    assert response.status_code == 200
    assert "No videos yet" in response.text


def test_upload_then_list(client, sample_video):
    created = upload(client, sample_video)
    assert created.status_code == 201, created.text
    body = created.json()
    assert body["title"] == "First clip"
    assert body["views"] == 0
    assert body["url"].startswith("/media/videos/")

    listed = client.get("/api/videos")
    assert listed.status_code == 200
    payload = listed.json()
    assert payload["total"] == 1
    assert payload["items"][0]["id"] == body["id"]


def test_uploaded_file_is_served(client, sample_video):
    created = upload(client, sample_video).json()
    response = client.get(created["url"])
    assert response.status_code == 200
    assert response.content.startswith(b"\x00\x00\x00\x18ftyp")


def test_watch_page_counts_a_view(client, sample_video):
    created = upload(client, sample_video).json()
    page = client.get(f"/v/{created['id']}")
    assert page.status_code == 200
    assert "First clip" in page.text
    assert client.get(f"/api/videos/{created['id']}").json()["views"] == 1


def test_search_matches_title_and_uploader(client, sample_video):
    upload(client, sample_video, title="Sunset over the river")
    upload(client, sample_video, title="City walk", uploader="Rina")

    by_title = client.get("/api/videos", params={"q": "sunset"}).json()
    assert by_title["total"] == 1
    assert by_title["items"][0]["title"] == "Sunset over the river"

    by_uploader = client.get("/api/videos", params={"q": "rina"}).json()
    assert by_uploader["total"] == 1
    assert by_uploader["items"][0]["title"] == "City walk"


def test_rejects_unknown_extension(client):
    response = client.post(
        "/api/videos",
        files={"file": ("notes.txt", b"hello", "text/plain")},
        data={"title": "Bad file"},
    )
    assert response.status_code == 400
    assert "Unsupported file type" in response.json()["detail"]
    assert client.get("/api/videos").json()["total"] == 0


def test_rejects_empty_file(client):
    response = client.post(
        "/api/videos",
        files={"file": ("empty.mp4", b"", "video/mp4")},
        data={"title": "Nothing"},
    )
    assert response.status_code == 400
    assert "empty" in response.json()["detail"].lower()


def test_rejects_oversize_file(client, sample_video, monkeypatch):
    monkeypatch.setattr(config, "MAX_UPLOAD_BYTES", 1024)
    response = upload(client, sample_video)
    assert response.status_code == 413
    assert client.get("/api/videos").json()["total"] == 0


def test_rejects_blank_title(client, sample_video):
    response = upload(client, sample_video, title="   ")
    assert response.status_code == 422


def test_missing_video_is_404(client):
    assert client.get("/api/videos/9999").status_code == 404
    assert client.get("/v/9999").status_code == 404


def test_pagination(client, sample_video):
    for index in range(15):
        assert upload(client, sample_video, title=f"Clip {index:02d}").status_code == 201

    first = client.get("/api/videos", params={"page": 1, "page_size": 12}).json()
    assert first["total"] == 15
    assert first["pages"] == 2
    assert len(first["items"]) == 12

    second = client.get("/api/videos", params={"page": 2, "page_size": 12}).json()
    assert len(second["items"]) == 3

    # A page past the end is clamped to the last page instead of returning nothing.
    beyond = client.get("/api/videos", params={"page": 99, "page_size": 12}).json()
    assert beyond["page"] == 2
    assert len(beyond["items"]) == 3
