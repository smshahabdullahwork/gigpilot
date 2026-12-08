from collections.abc import Callable


class FakeProvider:
    """Deterministic stand-in for a real LLM, used in tests and demo mode."""

    def __init__(self, responses: list[str] | Callable[[list[dict]], str] | None = None):
        self._responses = responses
        self.calls: list[list[dict]] = []

    def complete(self, messages: list[dict]) -> str:
        self.calls.append(messages)
        if callable(self._responses):
            return self._responses(messages)
        if self._responses:
            idx = min(len(self.calls) - 1, len(self._responses) - 1)
            return self._responses[idx]
        return "fake response"
