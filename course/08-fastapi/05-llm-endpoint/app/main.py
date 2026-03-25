from __future__ import annotations

from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException

from .chat import ChatRequest, ChatResponse, ChatService, FakeLLM, LLMClient, UpstreamError

app = FastAPI(title="Help-desk chat")


def get_llm() -> LLMClient:
    return FakeLLM()  # production: build the configured adapter here (composition root)


@app.post("/v1/chat", response_model=ChatResponse)
def chat(request: ChatRequest, llm: Annotated[LLMClient, Depends(get_llm)]) -> ChatResponse:
    try:
        return ChatService(llm).reply(request)
    except UpstreamError as exc:
        raise HTTPException(
            status_code=502, detail="the language model provider is unavailable"
        ) from exc
