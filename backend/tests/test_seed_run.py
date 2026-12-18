import uuid

import chromadb
from sqlmodel import select

from app.llm import FakeProvider, LLMClient
from app.llm.demo import demo_reply
from app.models import Job, ProfileItem, Proposal
from app.profile.embeddings import HashEmbedder
from app.profile.store import ProfileStore
from app.seed import JOBS, NOTES
from app.seed.run import seed_all, seed_if_empty, seed_jobs, seed_notes, seed_proposal


def _store() -> ProfileStore:
    return ProfileStore(chromadb.EphemeralClient(), HashEmbedder(), uuid.uuid4().hex)


def test_seed_notes_adds_each_note_once(db):
    store = _store()
    assert seed_notes(db, store) == len(NOTES)
    seed_notes(db, store)
    assert len(db.exec(select(ProfileItem)).all()) == len(NOTES)


def test_seed_jobs_ingests_and_analyzes(db):
    jobs = seed_jobs(db)
    assert len(jobs) == len(JOBS)
    assert all(j.analysis is not None and j.red_flags is not None for j in jobs)


def test_seed_jobs_twice_does_not_duplicate(db):
    seed_jobs(db)
    seed_jobs(db)
    assert len(db.exec(select(Job)).all()) == len(JOBS)


def test_seed_proposal_saves_a_refined_draft(db):
    store = _store()
    seed_notes(db, store)
    job = seed_jobs(db)[0]
    client = LLMClient("fake", "demo", fake=FakeProvider(demo_reply), retry_wait_min=0)
    proposal = seed_proposal(db, store, job, client)
    assert proposal.status == "draft" and proposal.job_id == job.id
    assert proposal.parts["hook"] and proposal.critique is not None
    assert proposal.projects_used


def _demo_client() -> LLMClient:
    return LLMClient("fake", "demo", fake=FakeProvider(demo_reply), retry_wait_min=0)


def test_seed_all_reports_counts_and_adds_one_proposal(db):
    assert seed_all(db, _store(), _demo_client()) == (len(NOTES), len(JOBS))
    assert len(db.exec(select(Proposal)).all()) == 1


def test_seed_if_empty_only_seeds_once(db):
    store, client = _store(), _demo_client()
    assert seed_if_empty(db, store, client) is True
    assert seed_if_empty(db, store, client) is False


def test_seed_if_empty_respects_existing_jobs(db):
    db.add(Job(raw_text="my own job posting text", content_hash="x", platform="upwork"))
    db.commit()
    assert seed_if_empty(db, _store(), _demo_client()) is False
    assert len(db.exec(select(Job)).all()) == 1


def test_scam_sample_gets_a_high_red_flag(db):
    scam = seed_jobs(db)[-1]
    severities = {f["severity"] for f in scam.red_flags["flags"]}
    assert "high" in severities
