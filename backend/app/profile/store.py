from dataclasses import dataclass

import chromadb
from chromadb.api import ClientAPI

from app.profile.embeddings import Embedder

COLLECTION = "profile"


@dataclass
class SearchHit:
    item_id: int
    chunk_index: int
    text: str
    score: float  # cosine similarity, higher is closer
    kind: str
    title: str


class ProfileStore:
    """Chunks of portfolio items in a Chroma collection, keyed back to ProfileItem rows."""

    def __init__(self, client: ClientAPI, embedder: Embedder, collection: str = COLLECTION):
        self.embedder = embedder
        self._col = client.get_or_create_collection(collection, metadata={"hnsw:space": "cosine"})

    def add(self, item_id: int, kind: str, title: str, chunks: list[str]) -> None:
        if not chunks:
            return
        self._col.add(
            ids=[f"{item_id}:{i}" for i in range(len(chunks))],
            documents=chunks,
            embeddings=self.embedder.embed(chunks),  # type: ignore[arg-type]
            metadatas=[
                {"item_id": item_id, "chunk": i, "kind": kind, "title": title}
                for i in range(len(chunks))
            ],
        )

    def delete(self, item_id: int) -> None:
        self._col.delete(where={"item_id": item_id})

    def search(self, query: str, limit: int = 5, kind: str | None = None) -> list[SearchHit]:
        if self._col.count() == 0:
            return []
        res = self._col.query(
            query_embeddings=self.embedder.embed([query]),  # type: ignore[arg-type]
            n_results=min(limit, self._col.count()),
            where={"kind": kind} if kind else None,
        )
        hits = []
        for doc, meta, dist in zip(
            res["documents"][0], res["metadatas"][0], res["distances"][0], strict=True
        ):
            hits.append(
                SearchHit(
                    item_id=int(meta["item_id"]),
                    chunk_index=int(meta["chunk"]),
                    text=doc,
                    score=round(1.0 - float(dist), 4),
                    kind=str(meta["kind"]),
                    title=str(meta["title"]),
                )
            )
        return hits


def make_client(path: str | None) -> ClientAPI:
    """Persistent client at `path`, or an in-memory one when path is empty."""
    return chromadb.PersistentClient(path=path) if path else chromadb.EphemeralClient()
