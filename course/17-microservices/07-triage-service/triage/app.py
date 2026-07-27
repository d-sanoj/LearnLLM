"""HTTP layer of the triage service."""

from __future__ import annotations

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from triage.classifier import KeywordFakeLLM, LLMClient, LLMUnavailable, TriageOut, classify


class TriageIn(BaseModel):
    subject: str = Field(min_length=1)
    body: str = Field(min_length=1)


def create_app(llm: LLMClient) -> FastAPI:
    app = FastAPI(title="triage", version="1.0.0")

    @app.get("/healthz")
    def healthz() -> dict[str, str]:
        return {"status": "ok"}

    @app.post(
        "/triage", operation_id="triageTicket", responses={503: {"description": "LLM unavailable"}}
    )
    def triage(data: TriageIn) -> TriageOut:
        try:
            return classify(llm, data.subject, data.body)
        except LLMUnavailable as exc:
            raise HTTPException(503, "LLM provider unavailable, retry later") from exc

    return app


def app_from_env() -> FastAPI:
    return create_app(KeywordFakeLLM())
