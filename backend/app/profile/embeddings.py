import hashlib
import math
import re
from typing import Protocol

from app.config import Settings, get_settings

_TOKEN = re.compile(r"[a-z0-9+#.]+")


class Embedder(Protocol):
    def embed(self, texts: list[str]) -> list[list[float]]: ...


class HashEmbedder:
    """Offline bag-of-words embedder: hashes tokens into a fixed vector.

    No API key or download needed, so tests and demo mode work. It matches shared words,
    not meaning; use a real embedding model for better recall.
    """

    def __init__(self, dim: int = 256):
        self.dim = dim

    def embed(self, texts: list[str]) -> list[list[float]]:
        return [self._one(t) for t in texts]

    def _one(self, text: str) -> list[float]:
        vec = [0.0] * self.dim
        for tok in _TOKEN.findall(text.lower()):
            digest = hashlib.md5(tok.encode(), usedforsecurity=False).digest()
            idx = int.from_bytes(digest[:4], "big") % self.dim
            vec[idx] += 1.0 if digest[4] % 2 else -1.0
        norm = math.sqrt(sum(v * v for v in vec)) or 1.0
        return [v / norm for v in vec]


class LiteLLMEmbedder:
    def __init__(self, model: str, timeout: float = 30.0):
        self.model = model
        self.timeout = timeout

    def embed(self, texts: list[str]) -> list[list[float]]:
        import litellm

        resp = litellm.embedding(model=self.model, input=texts, timeout=self.timeout)
        return [item["embedding"] for item in resp.data]


def get_embedder(settings: Settings | None = None) -> Embedder:
    s = settings or get_settings()
    if s.embedding_provider == "hash":
        return HashEmbedder()
    return LiteLLMEmbedder(f"{s.embedding_provider}/{s.embedding_model}")
