"""FastAPI app exposing the vector store."""

from __future__ import annotations

from typing import Annotated

from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field

from search.store import Embedder, HashingEmbedder, InMemoryStore, Record, VectorStore


class DocIn(BaseModel):
    id: str = Field(min_length=1, max_length=128)
    text: str = Field(min_length=1, max_length=10_000)
    tags: list[str] = Field(default_factory=list, max_length=20)


class IndexRequest(BaseModel):
    documents: list[DocIn] = Field(min_length=1, max_length=500)


class Hit(BaseModel):
    id: str
    text: str
    tags: list[str]
    score: float


class SearchResponse(BaseModel):
    query: str
    hits: list[Hit]


def create_app(embedder: Embedder | None = None, store: VectorStore | None = None) -> FastAPI:
    app = FastAPI(title="Semantic search")
    vs: VectorStore = store or InMemoryStore(embedder or HashingEmbedder())

    @app.get("/healthz")
    def healthz() -> dict[str, int | str]:
        return {"status": "ok", "documents": len(vs)}

    @app.post("/documents", status_code=201)
    def index(req: IndexRequest) -> dict[str, int]:
        vs.upsert([Record(d.id, d.text, d.tags) for d in req.documents])
        return {"indexed": len(req.documents)}

    @app.delete("/documents/{doc_id}", status_code=204)
    def delete(doc_id: str) -> None:
        if not vs.delete(doc_id):
            raise HTTPException(404, "document not found")

    @app.get("/search")
    def search(
        q: Annotated[str, Query(min_length=1, max_length=1000)],
        k: Annotated[int, Query(ge=1, le=50)] = 5,
        tag: str | None = None,
    ) -> SearchResponse:
        matches = vs.search(q, k, tag)
        hits = [
            Hit(id=m.record.id, text=m.record.text, tags=m.record.tags, score=m.score)
            for m in matches
        ]
        return SearchResponse(query=q, hits=hits)

    return app


app = create_app()
