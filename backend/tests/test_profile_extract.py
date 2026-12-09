import chromadb
import httpx
import pytest
from pdfs import make_pdf

from app.profile.embeddings import HashEmbedder
from app.profile.extract import (
    ExtractError,
    fetch_github_readme,
    markdown_title,
    parse_github_repo,
    pdf_to_text,
)
from app.profile.store import ProfileStore


def test_hash_embedder_is_deterministic_and_normalised():
    e = HashEmbedder()
    a, b = e.embed(["python fastapi"]), e.embed(["python fastapi"])
    assert a == b
    assert sum(v * v for v in a[0]) == pytest.approx(1.0)


def test_store_search_ranks_shared_words_first_and_filters_kind():
    store = ProfileStore(chromadb.EphemeralClient(), HashEmbedder(), collection="t-store")
    store.add(1, "project", "API", ["built a fastapi backend with postgres"])
    store.add(2, "cv", "CV", ["wordpress theme design and woocommerce shops"])
    hits = store.search("fastapi postgres backend")
    assert hits[0].item_id == 1 and hits[0].score > hits[1].score
    assert [h.item_id for h in store.search("shops", kind="cv")] == [2]
    store.delete(1)
    assert [h.item_id for h in store.search("fastapi")] == [2]


def test_store_search_empty_collection():
    store = ProfileStore(chromadb.EphemeralClient(), HashEmbedder(), collection="t-empty")
    assert store.search("anything") == []


def test_pdf_to_text_reads_text():
    text = pdf_to_text(make_pdf(["Jane Doe", "Python developer"]))
    assert "Python developer" in text


def test_pdf_to_text_rejects_garbage_and_blank():
    with pytest.raises(ExtractError):
        pdf_to_text(b"not a pdf")
    with pytest.raises(ExtractError):
        pdf_to_text(make_pdf([]))


def test_markdown_title():
    assert markdown_title("intro\n# My App\nbody", "x") == "My App"
    assert markdown_title("no heading", "fallback") == "fallback"


@pytest.mark.parametrize(
    "url", ["https://gitlab.com/a/b", "https://github.com/onlyowner", "nonsense"]
)
def test_parse_github_repo_rejects(url):
    with pytest.raises(ExtractError):
        parse_github_repo(url)


def test_parse_github_repo_variants():
    assert parse_github_repo("https://github.com/me/proj.git") == ("me", "proj")
    assert parse_github_repo("https://www.github.com/me/proj/") == ("me", "proj")


@pytest.mark.parametrize(("status", "ok"), [(200, True), (404, False), (500, False)])
def test_fetch_readme_status_handling(status, ok):
    def handler(request):
        assert request.url.path == "/repos/me/proj/readme"
        return httpx.Response(status, text="# Hi")

    client = httpx.Client(transport=httpx.MockTransport(handler))
    if ok:
        assert fetch_github_readme("me", "proj", client) == "# Hi"
    else:
        with pytest.raises(ExtractError):
            fetch_github_readme("me", "proj", client)


def test_fetch_readme_network_error():
    def handler(request):
        raise httpx.ConnectError("down")

    client = httpx.Client(transport=httpx.MockTransport(handler))
    with pytest.raises(ExtractError):
        fetch_github_readme("me", "proj", client)


def test_get_embedder_selects_by_setting(monkeypatch):
    from app.config import Settings
    from app.profile.embeddings import LiteLLMEmbedder, get_embedder

    assert isinstance(get_embedder(Settings(embedding_provider="hash")), HashEmbedder)
    e = get_embedder(Settings(embedding_provider="gemini", embedding_model="m"))
    assert isinstance(e, LiteLLMEmbedder) and e.model == "gemini/m"

    class Resp:
        data = [{"embedding": [0.1, 0.2]}]

    import litellm

    monkeypatch.setattr(litellm, "embedding", lambda **kw: Resp())
    assert e.embed(["x"]) == [[0.1, 0.2]]
