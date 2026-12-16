from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlmodel import Session

from app.analytics.money import UnknownCurrency, to_pkr
from app.api.profile import StoreDep
from app.config import get_settings
from app.db import get_session
from app.llm import LLMClient, LLMError, get_llm_client
from app.models import Job
from app.proposals.schema import ProposalOptions
from app.proposals.status import ProposalStatus
from app.proposals.writer import ProposalError
from app.schemas.proposals import OutcomeUpdate, ProposalRead, ProposalUpdate, StatusChange
from app.services.proposals import (
    InvalidTransition,
    OutcomeNotAllowed,
    change_status,
    create_draft,
    get_proposal,
    list_by_status,
    list_proposals,
    record_outcome,
    update_body,
)

router = APIRouter(prefix="/jobs/{job_id}/proposals", tags=["proposals"])

SessionDep = Annotated[Session, Depends(get_session)]


def get_writer_llm() -> LLMClient:
    """LLM used to write proposals. Overridden in tests."""
    return get_llm_client()


WriterDep = Annotated[LLMClient, Depends(get_writer_llm)]


def _job_or_404(session: Session, job_id: int) -> Job:
    job = session.get(Job, job_id)
    if job is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "job not found")
    return job


@router.post(
    "",
    response_model=ProposalRead,
    status_code=status.HTTP_201_CREATED,
    responses={404: {"description": "No such job"}, 502: {"description": "The LLM failed"}},
)
def draft_proposal(
    job_id: int,
    session: SessionDep,
    store: StoreDep,
    llm: WriterDep,
    options: ProposalOptions | None = None,
    refine: bool | None = None,
) -> ProposalRead:
    """Write a proposal from the best-matching portfolio projects and save it as a draft.

    The critic scores it and the reviser improves it (max 2 loops) unless `refine=false`;
    the default comes from REFINE_PROPOSALS."""
    settings = get_settings()
    job = _job_or_404(session, job_id)
    try:
        proposal = create_draft(
            session,
            store,
            job,
            options or ProposalOptions(),
            llm,
            refine_draft=settings.refine_proposals if refine is None else refine,
            max_revisions=settings.max_revisions,
            pass_score=settings.critic_pass_score,
        )
    except (LLMError, ProposalError) as exc:
        raise HTTPException(
            status.HTTP_502_BAD_GATEWAY, f"could not write proposal: {exc}"
        ) from exc
    return ProposalRead.model_validate(proposal)


@router.get("", response_model=list[ProposalRead], responses={404: {"description": "No such job"}})
def get_proposals(job_id: int, session: SessionDep) -> list[ProposalRead]:
    """Drafts for a job, newest first."""
    _job_or_404(session, job_id)
    return [ProposalRead.model_validate(p) for p in list_proposals(session, job_id)]


@router.patch(
    "/{proposal_id}",
    response_model=ProposalRead,
    responses={404: {"description": "No such job or proposal"}},
)
def edit_proposal(
    job_id: int, proposal_id: int, update: ProposalUpdate, session: SessionDep
) -> ProposalRead:
    """Save a hand-edited proposal text."""
    _job_or_404(session, job_id)
    proposal = get_proposal(session, job_id, proposal_id)
    if proposal is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "proposal not found")
    return ProposalRead.model_validate(update_body(session, proposal, update.body))


@router.post(
    "/{proposal_id}/status",
    response_model=ProposalRead,
    responses={
        404: {"description": "No such job or proposal"},
        409: {"description": "That status change is not allowed"},
    },
)
def set_status(
    job_id: int, proposal_id: int, change: StatusChange, session: SessionDep
) -> ProposalRead:
    """Move a proposal along draft -> approved -> sent -> replied -> hired (or lost)."""
    _job_or_404(session, job_id)
    proposal = get_proposal(session, job_id, proposal_id)
    if proposal is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "proposal not found")
    try:
        proposal = change_status(session, proposal, change.status)
    except InvalidTransition as exc:
        raise HTTPException(status.HTTP_409_CONFLICT, str(exc)) from exc
    return ProposalRead.model_validate(proposal)


@router.put(
    "/{proposal_id}/outcome",
    response_model=ProposalRead,
    responses={
        404: {"description": "No such job or proposal"},
        409: {"description": "The proposal is not sent or hired yet"},
        422: {"description": "Bad value, or a currency with no PKR rate"},
    },
)
def set_outcome(
    job_id: int, proposal_id: int, outcome: OutcomeUpdate, session: SessionDep
) -> ProposalRead:
    """Record connects spent (once sent) and money earned (once hired) for analytics."""
    _job_or_404(session, job_id)
    proposal = get_proposal(session, job_id, proposal_id)
    if proposal is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "proposal not found")
    if outcome.earned_amount is not None:
        try:
            to_pkr(outcome.earned_amount, outcome.earned_currency, get_settings().pkr_rates)
        except UnknownCurrency as exc:
            raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, str(exc)) from exc
    try:
        proposal = record_outcome(session, proposal, **outcome.model_dump())
    except OutcomeNotAllowed as exc:
        raise HTTPException(status.HTTP_409_CONFLICT, str(exc)) from exc
    return ProposalRead.model_validate(proposal)


queue_router = APIRouter(prefix="/proposals", tags=["proposals"])


@queue_router.get("", response_model=list[ProposalRead])
def proposal_queue(
    session: SessionDep,
    status_filter: Annotated[ProposalStatus | None, Query(alias="status")] = None,
    limit: Annotated[int, Query(ge=1, le=500)] = 100,
) -> list[ProposalRead]:
    """Proposals across all jobs, newest first. Filter with `?status=approved` for the queue."""
    return [ProposalRead.model_validate(p) for p in list_by_status(session, status_filter, limit)]
