import uuid

import chromadb
import pytest
from pdfs import make_pdf

from app.api.profile import get_readme_fetcher, get_store
from app.profile.embeddings import HashEmbedder
from app.profile.extract import ExtractError
from app.profile.store import ProfileStore


@pytest.fixture
def readmes():
    return {"me/proj": "# Proj\n\nA scraper built with playwright and celery."}


@pytest.fixture
def pclient(client, readmes):
    store = ProfileStore(chromadb.EphemeralClient(), HashEmbedder(), uuid.uuid4().hex)

    def fetch(owner, repo):
        try:
            return readmes[f"{owner}/{repo}"]
        except KeyError:
            raise ExtractError("no README found") from None

    client.app.dependency_overrides[get_store] = lambda: store
    client.app.dependency_overrides[get_readme_fetcher] = lambda: fetch
    return client


def upload(c, lines):
    return c.post("/profile/cv", files={"file": ("cv.pdf", make_pdf(lines), "application/pdf")})


def test_upload_cv_and_search(pclient):
    r = upload(pclient, ["Senior Django developer", "Built payment APIs with stripe"])
    assert r.status_code == 201
    assert r.json()["kind"] == "cv" and r.json()["chunk_count"] == 1
    hits = pclient.get("/profile/search", params={"q": "stripe payment"}).json()
    assert hits[0]["kind"] == "cv" and "stripe" in hits[0]["text"]


def test_reuploading_cv_replaces_it(pclient):
    upload(pclient, ["old cv about cobol"])
    upload(pclient, ["new cv about rust"])
    items = pclient.get("/profile/items").json()
    assert len(items) == 1
    assert pclient.get("/profile/search", params={"q": "cobol"}).json()[0]["text"].find("rust") >= 0


def test_upload_rejects_non_pdf(pclient):
    r = pclient.post("/profile/cv", files={"file": ("cv.pdf", b"hello", "application/pdf")})
    assert r.status_code == 422


def test_upload_rejects_oversize(pclient, monkeypatch):
    monkeypatch.setattr("app.api.profile.MAX_UPLOAD_BYTES", 10)
    assert upload(pclient, ["some longer text"]).status_code == 413


def test_notes_title_from_heading_and_replace(pclient):
    r = pclient.post("/profile/notes", json={"content": "# Shop Bot\nTelegram bot in aiogram."})
    assert r.status_code == 201 and r.json()["title"] == "Shop Bot"
    pclient.post("/profile/notes", json={"content": "# Shop Bot\nNow with webhooks."})
    items = pclient.get("/profile/items", params={"kind": "project"}).json()
    assert len(items) == 1


def test_notes_validation(pclient):
    assert pclient.post("/profile/notes", json={"content": ""}).status_code == 422


def test_github_import(pclient):
    r = pclient.post("/profile/github", json={"url": "https://github.com/Me/Proj"})
    assert r.status_code == 422  # unknown repo (case-sensitive fixture)
    r = pclient.post("/profile/github", json={"url": "https://github.com/me/proj"})
    assert r.status_code == 201 and r.json()["title"] == "me/proj"
    hits = pclient.get("/profile/search", params={"q": "playwright", "kind": "readme"}).json()
    assert hits[0]["title"] == "me/proj"


def test_github_bad_url(pclient):
    r = pclient.post("/profile/github", json={"url": "https://example.com/a/b"})
    assert r.status_code == 422


def test_github_empty_readme(pclient, readmes):
    readmes["me/empty"] = "  "
    assert (
        pclient.post("/profile/github", json={"url": "https://github.com/me/empty"}).status_code
        == 422
    )


def test_delete_item_removes_it_from_search(pclient):
    item = pclient.post("/profile/notes", json={"title": "N", "content": "unique zebra"}).json()
    assert pclient.delete(f"/profile/items/{item['id']}").status_code == 204
    assert pclient.get("/profile/search", params={"q": "zebra"}).json() == []
    assert pclient.delete(f"/profile/items/{item['id']}").status_code == 404


def test_search_validation_and_empty(pclient):
    assert pclient.get("/profile/search").status_code == 422
    assert pclient.get("/profile/search", params={"q": "x"}).json() == []
