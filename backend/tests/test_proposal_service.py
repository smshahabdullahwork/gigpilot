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
from app.proposals.status import ProposalStatus
from app.services.proposals import (
    InvalidTransition,
    change_status,
    create_draft,
    get_proposal,
    list_by_status,
    list_proposals,
    update_body,
)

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


def _routing_llm(first: dict, revised: dict) -> LLMClient:
    scores = json.dumps(dict(specificity=9, relevance=9, cliches=10, length=9, issues=[]))
    drafts = iter([first, revised])

    def respond(messages: list[dict]) -> str:
        system = messages[0]["content"]
        if "strict editor" in system:
            return scores
        return json.dumps(next(drafts))

    return LLMClient("fake", "m", fake=FakeProvider(respond), max_retries=1)


def test_refine_saves_improved_draft_with_scores(db, store, job):
    weak = dict(hook="Dear Sir", proof="I am good", plan="ok", question="Ok?")
    strong = dict(
        hook="Your FastAPI PostgreSQL backend needs a clean schema first.",
        proof="My Shop API used FastAPI and PostgreSQL in production for 40 orders a day.",
        plan="Model the schema. Add migrations. Write tests for every backend endpoint.",
        question="Which tables must stay backward compatible during the move to PostgreSQL?",
    )
    proposal = create_draft(
        db, store, job, ProposalOptions(), _routing_llm(weak, strong), refine_draft=True
    )
    assert proposal.revisions == 1
    assert proposal.parts["hook"] == strong["hook"]
    assert proposal.first_score < proposal.critique["overall"]
    assert set(proposal.critique) >= {"specificity", "relevance", "cliches", "length", "issues"}


def test_refine_is_off_by_default(db, store, job):
    proposal = create_draft(db, store, job, ProposalOptions(), _llm())
    assert proposal.critique is None and proposal.first_score is None
    assert proposal.revisions == 0


def test_list_is_newest_first(db, store, job):
    first = create_draft(db, store, job, ProposalOptions(), _llm())
    second = create_draft(db, store, job, ProposalOptions(), _llm())
    assert [p.id for p in list_proposals(db, job.id)] == [second.id, first.id]


def test_update_body_saves_edit(db, store, job):
    proposal = create_draft(db, store, job, ProposalOptions(), _llm())
    updated = update_body(db, proposal, "my own words")
    assert updated.body == "my own words"
    assert updated.parts["hook"] == "H"
    assert updated.status == "draft"


def test_get_proposal_checks_job(db, store, job):
    proposal = create_draft(db, store, job, ProposalOptions(), _llm())
    assert get_proposal(db, job.id, proposal.id).id == proposal.id
    assert get_proposal(db, job.id + 1, proposal.id) is None
    assert get_proposal(db, job.id, 9999) is None


def test_change_status_follows_the_pipeline(db, store, job):
    proposal = create_draft(db, store, job, ProposalOptions(), _llm())
    assert change_status(db, proposal, ProposalStatus.APPROVED).status == "approved"
    assert change_status(db, proposal, ProposalStatus.SENT).status == "sent"


def test_change_status_rejects_skipping_approval(db, store, job):
    proposal = create_draft(db, store, job, ProposalOptions(), _llm())
    with pytest.raises(InvalidTransition):
        change_status(db, proposal, ProposalStatus.SENT)
    assert proposal.status == "draft"


def test_list_by_status_filters_across_jobs(db, store, job):
    first = create_draft(db, store, job, ProposalOptions(), _llm())
    second = create_draft(db, store, job, ProposalOptions(), _llm())
    change_status(db, first, ProposalStatus.APPROVED)
    assert [p.id for p in list_by_status(db)] == [second.id, first.id]
    assert [p.id for p in list_by_status(db, ProposalStatus.APPROVED)] == [first.id]
    assert list_by_status(db, ProposalStatus.SENT) == []
    assert len(list_by_status(db, limit=1)) == 1
