from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import alerts, analytics, costs, health, jobs, profile, proposals
from app.api import settings as settings_api
from app.config import get_settings
from app.db import init_db
from app.logging import setup_logging


def _seed_demo() -> None:
    """Fill a fresh demo database so the dashboard is not empty on first open."""
    from sqlmodel import Session

    from app.api.profile import get_store
    from app.db import get_engine
    from app.llm import get_llm_client
    from app.seed.run import seed_if_empty

    engine = get_engine()
    with Session(engine) as session:
        seed_if_empty(session, get_store(), get_llm_client(engine=engine))


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    settings = get_settings()
    if settings.db_auto_create:
        init_db()
    if settings.demo_mode:
        _seed_demo()
    yield


def create_app() -> FastAPI:
    settings = get_settings()
    setup_logging(settings.log_level)

    app = FastAPI(title=settings.app_name, version=settings.version, lifespan=lifespan)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["http://localhost:3000"],
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.include_router(health.router)
    app.include_router(alerts.router)
    app.include_router(analytics.router)
    app.include_router(costs.router)
    app.include_router(jobs.router)
    app.include_router(profile.router)
    app.include_router(proposals.router)
    app.include_router(proposals.queue_router)
    app.include_router(settings_api.router)
    return app


app = create_app()
