"""`python -m app.seed`: load the demo data into the configured database and Chroma store."""

import logging

from sqlmodel import Session, select

from app.api.profile import get_store
from app.db import get_engine, init_db
from app.llm import get_llm_client
from app.models import Proposal
from app.seed.run import seed_jobs, seed_notes, seed_proposal

log = logging.getLogger("gigpilot.seed")


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    init_db()
    store = get_store()
    engine = get_engine()
    llm = get_llm_client(engine=engine)
    with Session(engine) as session:
        notes = seed_notes(session, store)
        jobs = seed_jobs(session, llm)
        if session.exec(select(Proposal)).first() is None:
            seed_proposal(session, store, jobs[0], llm)
    log.info("seeded %d notes and %d jobs", notes, len(jobs))


if __name__ == "__main__":
    main()
