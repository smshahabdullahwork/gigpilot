import json
import uuid

import chromadb
import pytest

from app.llm import LLMClient
from app.llm.fake import FakeProvider
from app.models import Job
from app.profile.embeddings import HashEmbedder
from app.profile.store import ProfileStore
from app.proposals.schema import Length, ProposalOptions, Tone
from app.services.proposals import create_draft, list_proposals

REPLY = json.dumps({"hook": "H", "proof": "P", "plan": "L", "question": "Q?"})


@pytest.fixture
def store():
    s = ProfileStore(chromadb.EphemeralClient(), HashEmbedder(), uuid.uuid4().hex)
    s.add(7, "project", "Shop API", ["FastAPI and PostgreSQL backend for an online shop"])
    return s


@pytest.fixture
def job(db):
    j = Job(raw_text="Need a FastAPI PostgreSQL backend", title="Backend dev")
    db.add(j)
    db.commit()
    return j


def _llm(reply: str = REPLY) -> LLMClient:
    return LLMClient("fake", "m", fake=FakeProvider([reply]), max_retries=1)


def test_creates_saved_draft(db, store, job):
    options = ProposalOptions(tone=Tone.FRIENDLY, length=Length.SHORT)
    proposal = create_draft(db, store, job, options, _llm())
    assert proposal.id and proposal.status == "draft"
    assert proposal.body == "H\n\nP\n\nL\n\nQ?"
    assert proposal.parts["question"] == "Q?"
    assert (proposal.tone, proposal.length) == ("friendly", "short")
    assert proposal.projects_used == [{"item_id": 7, "title": "Shop API", "kind": "project"}]


def test_prompt_includes_the_picked_project(db, store, job):
    llm = _llm()
    create_draft(db, store, job, ProposalOptions(), llm)
    assert "[Shop API]" in llm.fake.calls[0][1]["content"]


def test_list_is_newest_first(db, store, job):
    first = create_draft(db, store, job, ProposalOptions(), _llm())
    second = create_draft(db, store, job, ProposalOptions(), _llm())
    assert [p.id for p in list_proposals(db, job.id)] == [second.id, first.id]
