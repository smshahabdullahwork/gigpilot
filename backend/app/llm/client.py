import logging
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import timedelta

from sqlalchemy.engine import Engine
from tenacity import retry, stop_after_attempt, wait_exponential

from app.config import Settings, get_settings
from app.llm.cache import PromptCache, cache_key
from app.llm.fake import FakeProvider
from app.llm.usage import Usage, estimate_cost, estimate_tokens

logger = logging.getLogger(__name__)


class LLMError(Exception):
    """Raised when the LLM call fails after all retries."""


@dataclass
class LLMResponse:
    text: str
    model: str
    usage: Usage = field(default_factory=Usage)
    cached: bool = False


# Called once per completed request, cached or not, so usage can be logged.
Recorder = Callable[[LLMResponse], None]


class LLMClient:
    def __init__(
        self,
        provider: str,
        model: str,
        timeout: float = 30.0,
        max_retries: int = 3,
        fake: FakeProvider | None = None,
        retry_wait_min: float = 1.0,
        cache: PromptCache | None = None,
        recorder: Recorder | None = None,
        prices: dict[str, list[float]] | None = None,
    ):
        self.provider = provider
        self.model = model
        self.timeout = timeout
        self.max_retries = max_retries
        self.fake = fake
        self.retry_wait_min = retry_wait_min
        self.cache = cache
        self.recorder = recorder
        self.prices = prices or {}

    @property
    def model_name(self) -> str:
        return f"{self.provider}/{self.model}"

    def _call(self, messages: list[dict]) -> tuple[str, Usage]:
        if self.provider == "fake":
            if self.fake is None:
                self.fake = FakeProvider()
            text = self.fake.complete(messages)
            return text, self._usage(messages, text, None)
        import litellm

        resp = litellm.completion(model=self.model_name, messages=messages, timeout=self.timeout)
        text = resp.choices[0].message.content or ""
        return text, self._usage(messages, text, getattr(resp, "usage", None))

    def _usage(self, messages: list[dict], text: str, reported) -> Usage:
        """Tokens the provider reported, or an estimate from the text when it reported none."""
        prompt = getattr(reported, "prompt_tokens", None)
        completion = getattr(reported, "completion_tokens", None)
        if not isinstance(prompt, int):
            prompt = sum(estimate_tokens(m["content"]) for m in messages)
        if not isinstance(completion, int):
            completion = estimate_tokens(text)
        cost = estimate_cost(self.model_name, prompt, completion, self.prices)
        return Usage(prompt, completion, cost)

    def _record(self, response: LLMResponse) -> LLMResponse:
        if self.recorder is not None:
            try:
                self.recorder(response)
            except Exception:  # logging usage must never break a request
                logger.warning("could not record LLM usage", exc_info=True)
        return response

    def complete(self, prompt: str, system: str | None = None) -> LLMResponse:
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})

        key = cache_key(self.model_name, system, prompt)
        if self.cache is not None:
            hit = self.cache.get(key)
            if hit is not None:
                return self._record(LLMResponse(hit, self.model_name, cached=True))

        @retry(
            stop=stop_after_attempt(self.max_retries),
            wait=wait_exponential(min=self.retry_wait_min, max=10),
            reraise=True,
        )
        def run() -> tuple[str, Usage]:
            return self._call(messages)

        try:
            text, usage = run()
        except Exception as exc:
            logger.error("LLM call failed after %s attempts: %s", self.max_retries, exc)
            raise LLMError(str(exc)) from exc
        if self.cache is not None:
            self.cache.set(key, text)
        return self._record(LLMResponse(text=text, model=self.model_name, usage=usage))


def get_llm_client(settings: Settings | None = None, engine: Engine | None = None) -> LLMClient:
    """Client wired to the app database: calls are logged and answers cached per settings."""
    from app.db import get_engine
    from app.llm.cache import DbPromptCache
    from app.services.llm_usage import record_call

    s = settings or get_settings()
    db = engine or get_engine()
    cache = (
        DbPromptCache(db, timedelta(hours=s.llm_cache_ttl_hours)) if s.llm_cache_enabled else None
    )
    provider, model, fake = s.llm_provider, s.llm_model, None
    if s.demo_mode:
        from app.llm.demo import demo_reply

        provider, model, fake = "fake", "demo", FakeProvider(demo_reply)
    return LLMClient(
        provider=provider,
        model=model,
        fake=fake,
        cache=cache,
        recorder=lambda response: record_call(db, response),
        prices=s.llm_prices,
    )
