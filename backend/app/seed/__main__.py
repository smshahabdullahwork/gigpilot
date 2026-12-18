"""`python -m app.seed`: load the demo data into the configured database and Chroma store."""

import logging

from sqlmodel import Session

from app.api.profile import get_store
from app.db import get_engine, init_db
from app.llm import get_llm_client
from app.seed.run import seed_all

log = logging.getLogger("gigpilot.seed")


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    init_db()
    engine = get_engine()
    with Session(engine) as session:
        notes, jobs = seed_all(session, get_store(), get_llm_client(engine=engine))
    log.info("seeded %d notes and %d jobs", notes, jobs)


if __name__ == "__main__":
    main()
