from sqlalchemy.engine import Engine
from sqlmodel import Session

from app.llm.client import LLMResponse
from app.models import LLMCall


def record_call(engine: Engine, response: LLMResponse) -> None:
    """Log one finished LLM request. Cached answers are stored with zero tokens and cost."""
    usage = response.usage
    with Session(engine) as session:
        session.add(
            LLMCall(
                model=response.model,
                prompt_tokens=usage.prompt_tokens,
                completion_tokens=usage.completion_tokens,
                cost_usd=usage.cost_usd,
                cached=response.cached,
            )
        )
        session.commit()
