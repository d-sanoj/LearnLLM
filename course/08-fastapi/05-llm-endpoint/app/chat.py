from __future__ import annotations

import uuid
from typing import Literal, Protocol

from pydantic import BaseModel, Field

SYSTEM_PROMPT = (
    "You are the internal IT help-desk assistant. Answer briefly and suggest a next step."
)


class UpstreamError(Exception):
    pass


class LLMClient(Protocol):
    def complete(self, messages: list[dict[str, str]]) -> tuple[str, int]: ...


class FakeLLM:
    def __init__(self, reply: str = "Try restarting the device.") -> None:
        self.reply = reply
        self.calls: list[list[dict[str, str]]] = []

    def complete(self, messages: list[dict[str, str]]) -> tuple[str, int]:
        self.calls.append(messages)
        return self.reply, sum(len(m["content"].split()) for m in messages)


class Turn(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(min_length=1, max_length=4000)


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=4000)
    history: list[Turn] = Field(default_factory=list, max_length=20)


class ChatResponse(BaseModel):
    answer: str
    tokens: int
    request_id: str


class ChatService:
    def __init__(self, llm: LLMClient) -> None:
        self.llm = llm

    def reply(self, request: ChatRequest) -> ChatResponse:
        messages = [{"role": "system", "content": SYSTEM_PROMPT}]
        messages += [t.model_dump() for t in request.history]
        messages.append({"role": "user", "content": request.message})
        answer, tokens = self.llm.complete(messages)
        return ChatResponse(answer=answer, tokens=tokens, request_id=uuid.uuid4().hex)
