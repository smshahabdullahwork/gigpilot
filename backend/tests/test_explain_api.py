import json

from app.api.jobs import get_explain_llm, get_parser_llm
from app.llm import LLMClient
from app.llm.fake import FakeProvider

REPLY = json.dumps(
    {
        "summary_urdu": "کلائنٹ کو API چاہیے۔",
        "summary_roman": "Client ko API chahiye.",
        "key_points": ["Budget $500"],
    }
)


def _setup(client, reply):
    client.app.dependency_overrides[get_parser_llm] = lambda: None
    fake = FakeProvider([reply])
    client.app.dependency_overrides[get_explain_llm] = lambda: LLMClient("fake", "m", fake=fake)


def test_explain_returns_urdu_and_language(client):
    _setup(client, REPLY)
    job = client.post("/jobs", json={"raw_text": "Need a FastAPI developer\nFixed price: $500"})
    resp = client.post(f"/jobs/{job.json()['id']}/explain")
    assert resp.status_code == 200
    body = resp.json()
    assert body["posting_language"] == "english"
    assert body["summary_roman"].startswith("Client ko")
    assert body["key_points"] == ["Budget $500"]


def test_explain_detects_roman_urdu_posting(client):
    _setup(client, REPLY)
    text = "Mujhe website banwani hai, aap kitne paisay lein ge aur kab tak kaam karen ge"
    job = client.post("/jobs", json={"raw_text": text}).json()
    assert client.post(f"/jobs/{job['id']}/explain").json()["posting_language"] == "roman_urdu"


def test_explain_unknown_job_is_404(client):
    _setup(client, REPLY)
    assert client.post("/jobs/999/explain").status_code == 404


def test_explain_bad_reply_is_502(client):
    _setup(client, "not json at all")
    job = client.post(
        "/jobs", json={"raw_text": "Need a FastAPI developer\nFixed price: $500"}
    ).json()
    assert client.post(f"/jobs/{job['id']}/explain").status_code == 502
