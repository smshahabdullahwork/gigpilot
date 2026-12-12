import json

from app.api.jobs import get_parser_llm, get_prep_llm
from app.llm import LLMClient
from app.llm.fake import FakeProvider

POSTING = "Need a FastAPI developer\nFixed price: $500"
REPLY = json.dumps(
    {"likely_questions": ["Have you shipped a FastAPI API?"], "clarifying_questions": ["Deadline?"]}
)


def _setup(client, reply):
    client.app.dependency_overrides[get_parser_llm] = lambda: None
    fake = FakeProvider([reply])
    client.app.dependency_overrides[get_prep_llm] = lambda: LLMClient("fake", "m", fake=fake)


def test_prep_returns_both_question_lists(client):
    _setup(client, REPLY)
    job = client.post("/jobs", json={"raw_text": POSTING}).json()
    resp = client.post(f"/jobs/{job['id']}/prep")
    assert resp.status_code == 200
    assert resp.json() == {
        "likely_questions": ["Have you shipped a FastAPI API?"],
        "clarifying_questions": ["Deadline?"],
    }


def test_prep_unknown_job_is_404(client):
    _setup(client, REPLY)
    assert client.post("/jobs/999/prep").status_code == 404


def test_prep_bad_reply_is_502(client):
    _setup(client, "nope")
    job = client.post("/jobs", json={"raw_text": POSTING}).json()
    assert client.post(f"/jobs/{job['id']}/prep").status_code == 502
