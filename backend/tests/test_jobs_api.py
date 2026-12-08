UPWORK_TEXT = (
    "Python developer for data pipeline\n"
    "Hourly: $25-$40\nIntermediate\n6 Connects to submit a proposal\n"
    "Payment method verified\nProposals: 5 to 10"
)


def test_post_job_creates_record(client):
    resp = client.post("/jobs", json={"raw_text": UPWORK_TEXT})
    assert resp.status_code == 201
    body = resp.json()
    assert body["id"] > 0
    assert body["platform"] == "upwork"
    assert body["title"] == "Python developer for data pipeline"
    assert body["url"] is None


def test_post_same_job_twice_returns_existing(client):
    first = client.post("/jobs", json={"raw_text": UPWORK_TEXT}).json()
    resp = client.post(
        "/jobs", json={"raw_text": UPWORK_TEXT + "\n", "url": "https://upwork.com/jobs/~01a"}
    )
    assert resp.status_code == 200
    again = resp.json()
    assert again["id"] == first["id"]
    assert again["seen_count"] == 2
    assert again["canonical_url"] == "https://upwork.com/jobs/~01a"
    assert again["last_seen_at"] >= first["last_seen_at"]


def test_post_job_keeps_original_url_and_detects_platform(client):
    url = "https://www.linkedin.com/jobs/view/4012345678/?trk=abc"
    body = client.post(
        "/jobs", json={"raw_text": "Backend engineer, remote, Python and AWS", "url": url}
    ).json()
    assert body["url"] == url
    assert body["platform"] == "linkedin"


def test_post_job_validation_errors(client):
    assert client.post("/jobs", json={"raw_text": "short"}).status_code == 422
    assert client.post("/jobs", json={}).status_code == 422
    bad_platform = {"raw_text": UPWORK_TEXT, "platform": "craigslist"}
    assert client.post("/jobs", json=bad_platform).status_code == 422


def _seed(client, n, prefix="Job number"):
    ids = []
    for i in range(n):
        text = f"{prefix} {i}: build something useful with Python and FastAPI"
        ids.append(client.post("/jobs", json={"raw_text": text}).json()["id"])
    return ids


def test_list_jobs_empty(client):
    assert client.get("/jobs").json() == {"items": [], "total": 0, "limit": 20, "offset": 0}


def test_list_jobs_newest_first_with_pagination(client):
    ids = _seed(client, 5)
    page = client.get("/jobs", params={"limit": 2}).json()
    assert page["total"] == 5
    assert [j["id"] for j in page["items"]] == ids[::-1][:2]
    nxt = client.get("/jobs", params={"limit": 2, "offset": 4}).json()
    assert [j["id"] for j in nxt["items"]] == [ids[0]]


def test_list_jobs_rejects_bad_paging(client):
    assert client.get("/jobs", params={"limit": 0}).status_code == 422
    assert client.get("/jobs", params={"limit": 101}).status_code == 422
    assert client.get("/jobs", params={"offset": -1}).status_code == 422


def test_list_jobs_filters_by_platform(client):
    _seed(client, 2)
    client.post("/jobs", json={"raw_text": "Logo design brief for a bakery", "platform": "fiverr"})
    client.post("/jobs", json={"raw_text": "Another buyer request on Fiverr for a banner"})
    page = client.get("/jobs", params={"platform": "fiverr"}).json()
    assert page["total"] == 2
    assert {j["platform"] for j in page["items"]} == {"fiverr"}
    assert client.get("/jobs", params={"platform": "nope"}).status_code == 422


def test_list_jobs_keyword_search_matches_all_words(client):
    client.post("/jobs", json={"raw_text": "Django REST API for a clinic, Postgres"})
    client.post("/jobs", json={"raw_text": "React dashboard with charts and Django backend"})
    client.post("/jobs", json={"raw_text": "Shopify theme tweaks for a clothing store"})
    assert client.get("/jobs", params={"q": "django"}).json()["total"] == 2
    assert client.get("/jobs", params={"q": "DJANGO react"}).json()["total"] == 1
    assert client.get("/jobs", params={"q": "  "}).json()["total"] == 3
    assert client.get("/jobs", params={"q": "laravel"}).json()["total"] == 0


def test_list_jobs_filters_by_date_range(client, db):
    from datetime import UTC, datetime

    from app.models import Job

    ids = _seed(client, 3)
    for job_id, day in zip(ids, (1, 5, 9), strict=True):
        job = db.get(Job, job_id)
        job.created_at = datetime(2026, 12, day, tzinfo=UTC)
        db.add(job)
    db.commit()

    def total(**params):
        return client.get("/jobs", params=params).json()["total"]

    assert total(since="2026-12-04T00:00:00Z") == 2
    assert total(until="2026-12-05T00:00:00Z") == 1
    assert total(since="2026-12-02T00:00:00Z", until="2026-12-06T00:00:00Z") == 1
    bad = client.get("/jobs", params={"since": "2026-12-06", "until": "2026-12-01"})
    assert bad.status_code == 422


def test_list_jobs_mixes_naive_and_aware_dates(client):
    _seed(client, 1)
    resp = client.get("/jobs", params={"since": "2000-01-01", "until": "2999-01-01T00:00:00+05:00"})
    assert resp.status_code == 200
    assert resp.json()["total"] == 1


def test_get_job_by_id(client):
    created = client.post("/jobs", json={"raw_text": UPWORK_TEXT}).json()
    resp = client.get(f"/jobs/{created['id']}")
    assert resp.status_code == 200
    assert resp.json() == created


def test_get_unknown_job_is_404(client):
    resp = client.get("/jobs/9999")
    assert resp.status_code == 404
    assert resp.json()["detail"] == "job not found"


def test_list_jobs_sorted_by_last_seen(client, db):
    from datetime import UTC, datetime

    from app.models import Job

    ids = _seed(client, 3)
    # Set times by hand: the Windows clock can give three quick inserts the same stamp.
    for job_id, minute in zip(ids, (1, 2, 3), strict=True):
        job = db.get(Job, job_id)
        job.created_at = job.last_seen_at = datetime(2026, 12, 1, 9, minute, tzinfo=UTC)
        db.add(job)
    db.get(Job, ids[0]).last_seen_at = datetime(2026, 12, 2, tzinfo=UTC)
    db.commit()

    by_seen = client.get("/jobs", params={"sort": "last_seen"}).json()["items"]
    assert by_seen[0]["id"] == ids[0]
    newest = client.get("/jobs").json()["items"]
    assert newest[0]["id"] == ids[-1]
    assert client.get("/jobs", params={"sort": "random"}).status_code == 422


def test_new_job_is_not_parsed_when_ingest_parsing_is_off(client, monkeypatch):
    _set_env(monkeypatch, "PARSE_ON_INGEST", "off")
    body = client.post("/jobs", json={"raw_text": UPWORK_TEXT}).json()
    assert body["parsed"] is None
    assert body["parsed_at"] is None
    assert body["parsed_with_llm"] is False


def _set_env(monkeypatch, name, value):
    from app.config import get_settings

    monkeypatch.setenv(name, value)
    get_settings.cache_clear()


def _use_fake_llm(client, replies):
    from app.api.jobs import get_parser_llm
    from app.llm import FakeProvider, LLMClient

    fake = FakeProvider(replies)
    client.app.dependency_overrides[get_parser_llm] = lambda: LLMClient("fake", "t", fake=fake)
    return fake


def test_parse_job_endpoint_stores_merged_fields(client):
    fake = _use_fake_llm(client, ['{"title": "Data pipeline in Python", "remote": true}'])
    job = client.post("/jobs", json={"raw_text": UPWORK_TEXT}).json()
    resp = client.post(f"/jobs/{job['id']}/parse")
    assert resp.status_code == 200
    body = resp.json()
    assert body["parsed_with_llm"] is True
    assert body["title"] == "Data pipeline in Python"
    parsed = body["parsed"]
    assert parsed["budget"]["type"] == "hourly" and parsed["budget"]["max"] == 40
    assert parsed["level"] == "intermediate"
    assert parsed["connects"] == 6
    assert parsed["client"]["payment_verified"] is True
    assert parsed["remote"] is True
    assert len(fake.calls) == 1
    assert client.get(f"/jobs/{job['id']}").json()["parsed"] == parsed


def test_parse_job_endpoint_falls_back_to_regex(client):
    _use_fake_llm(client, ["not json"])
    job = client.post("/jobs", json={"raw_text": UPWORK_TEXT}).json()
    body = client.post(f"/jobs/{job['id']}/parse").json()
    assert body["parsed_with_llm"] is False
    assert body["parsed"]["budget"]["min"] == 25


def test_parse_unknown_job_is_404(client):
    _use_fake_llm(client, ["{}"])
    assert client.post("/jobs/404/parse").status_code == 404


def test_parser_llm_respects_setting(monkeypatch):
    from app.api.jobs import get_parser_llm

    monkeypatch.setenv("PARSE_WITH_LLM", "false")
    assert get_parser_llm() is None
    monkeypatch.setenv("PARSE_WITH_LLM", "true")
    monkeypatch.setenv("LLM_PROVIDER", "fake")
    from app.config import get_settings

    get_settings.cache_clear()
    assert get_parser_llm().provider == "fake"


def test_new_job_gets_regex_fields_by_default(client):
    fake = _use_fake_llm(client, ["{}"])
    body = client.post("/jobs", json={"raw_text": UPWORK_TEXT}).json()
    assert body["parsed"]["budget"]["min"] == 25
    assert body["parsed_with_llm"] is False
    assert fake.calls == []


def test_ingest_can_run_the_llm_parse(client, monkeypatch):
    _set_env(monkeypatch, "PARSE_ON_INGEST", "llm")
    fake = _use_fake_llm(client, ['{"title": "Pipeline work"}'])
    body = client.post("/jobs", json={"raw_text": UPWORK_TEXT}).json()
    assert body["parsed_with_llm"] is True
    assert body["title"] == "Pipeline work"
    # A duplicate capture must not pay for a second LLM call.
    client.post("/jobs", json={"raw_text": UPWORK_TEXT})
    assert len(fake.calls) == 1
