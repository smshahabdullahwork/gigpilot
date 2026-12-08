import logging
from dataclasses import dataclass

from tenacity import retry, stop_after_attempt, wait_exponential

from app.config import Settings, get_settings
from app.llm.fake import FakeProvider

logger = logging.getLogger(__name__)


class LLMError(Exception):
    """Raised when the LLM call fails after all retries."""


@dataclass
class LLMResponse:
    text: str
    model: str


class LLMClient:
    def __init__(
        self,
        provider: str,
        model: str,
        timeout: float = 30.0,
        max_retries: int = 3,
        fake: FakeProvider | None = None,
        retry_wait_min: float = 1.0,
    ):
        self.provider = provider
        self.model = model
        self.timeout = timeout
        self.max_retries = max_retries
        self.fake = fake
        self.retry_wait_min = retry_wait_min

    @property
    def model_name(self) -> str:
        return f"{self.provider}/{self.model}"

    def _call(self, messages: list[dict]) -> str:
        if self.provider == "fake":
            if self.fake is None:
                self.fake = FakeProvider()
            return self.fake.complete(messages)
        import litellm

        resp = litellm.completion(model=self.model_name, messages=messages, timeout=self.timeout)
        return resp.choices[0].message.content or ""

    def complete(self, prompt: str, system: str | None = None) -> LLMResponse:
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})

        @retry(
            stop=stop_after_attempt(self.max_retries),
            wait=wait_exponential(min=self.retry_wait_min, max=10),
            reraise=True,
        )
        def run() -> str:
            return self._call(messages)

        try:
            text = run()
        except Exception as exc:
            logger.error("LLM call failed after %s attempts: %s", self.max_retries, exc)
            raise LLMError(str(exc)) from exc
        return LLMResponse(text=text, model=self.model_name)


def get_llm_client(settings: Settings | None = None) -> LLMClient:
    s = settings or get_settings()
    return LLMClient(provider=s.llm_provider, model=s.llm_model)
