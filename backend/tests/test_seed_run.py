import uuid

import chromadb
from sqlmodel import select

from app.models import Job, ProfileItem
from app.profile.embeddings import HashEmbedder
from app.profile.store import ProfileStore
from app.seed import JOBS, NOTES
from app.seed.run import seed_jobs, seed_notes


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


def test_scam_sample_gets_a_high_red_flag(db):
    scam = seed_jobs(db)[-1]
    severities = {f["severity"] for f in scam.red_flags["flags"]}
    assert "high" in severities
