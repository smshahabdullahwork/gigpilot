from dataclasses import dataclass

# Rough rule of thumb for English text. Only used when the provider reports no usage.
CHARS_PER_TOKEN = 4


@dataclass(frozen=True)
class Usage:
    prompt_tokens: int = 0
    completion_tokens: int = 0
    cost_usd: float = 0.0

    @property
    def total_tokens(self) -> int:
        return self.prompt_tokens + self.completion_tokens


def estimate_tokens(text: str) -> int:
    """Token count guessed from length: at least 1 for any non-empty text."""
    return 0 if not text else max(1, len(text) // CHARS_PER_TOKEN)


def estimate_cost(
    model: str, prompt_tokens: int, completion_tokens: int, prices: dict[str, list[float]]
) -> float:
    """USD cost from a table of `model -> [input, output]` prices per million tokens.

    A model missing from the table costs 0, which is right for free tiers and the fake LLM."""
    price = prices.get(model)
    if not price or len(price) != 2:
        return 0.0
    return (prompt_tokens * price[0] + completion_tokens * price[1]) / 1_000_000
