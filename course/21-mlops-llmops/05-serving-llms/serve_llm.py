"""A minimal OpenAI-compatible chat completions server around a tiny local model."""

from __future__ import annotations

import json
import time
import uuid
from collections.abc import Iterator
from typing import Any, Literal, Protocol

from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

MODEL_ID = "HuggingFaceTB/SmolLM2-135M-Instruct"


class Message(BaseModel):
    role: Literal["system", "user", "assistant"]
    content: str


class ChatRequest(BaseModel):
    model: str
    messages: list[Message] = Field(min_length=1)
    max_tokens: int = Field(default=64, ge=1, le=512)
    temperature: float = Field(default=0.0, ge=0.0, le=2.0)
    stream: bool = False


class Backend(Protocol):
    name: str

    def generate(
        self, messages: list[dict[str, str]], max_tokens: int, temperature: float
    ) -> tuple[list[str], int]:
        """Return generated text pieces and the prompt token count."""
        ...


class EchoBackend:
    name = "echo"

    def generate(
        self, messages: list[dict[str, str]], max_tokens: int, temperature: float
    ) -> tuple[list[str], int]:
        words = ("You said: " + messages[-1]["content"]).split()[:max_tokens]
        prompt_tokens = sum(len(m["content"].split()) for m in messages)
        return [w + " " for w in words], prompt_tokens


class HFBackend:
    def __init__(self, model_id: str = MODEL_ID) -> None:
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer

        self.name = model_id
        self.torch = torch
        self.tok = AutoTokenizer.from_pretrained(model_id)
        self.model = AutoModelForCausalLM.from_pretrained(model_id, dtype=torch.float32).eval()

    def generate(
        self, messages: list[dict[str, str]], max_tokens: int, temperature: float
    ) -> tuple[list[str], int]:
        text = self.tok.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
        inputs = self.tok(text, return_tensors="pt")
        kwargs: dict[str, Any] = {"max_new_tokens": max_tokens, "do_sample": temperature > 0}
        if temperature > 0:
            kwargs["temperature"] = temperature
        with self.torch.no_grad():
            out = self.model.generate(**inputs, **kwargs, pad_token_id=self.tok.eos_token_id)
        new = out[0, inputs["input_ids"].shape[1] :]
        pieces = [str(self.tok.decode([t], skip_special_tokens=True)) for t in new]
        return [p for p in pieces if p], int(inputs["input_ids"].shape[1])


def create_app(backend: Backend) -> FastAPI:
    app = FastAPI(title="mini-openai-compatible")

    @app.get("/v1/models")
    def models() -> dict[str, Any]:
        return {
            "object": "list",
            "data": [{"id": backend.name, "object": "model", "owned_by": "local"}],
        }

    @app.post("/v1/chat/completions", response_model=None)
    def chat(req: ChatRequest) -> dict[str, Any] | StreamingResponse:
        if req.model != backend.name:
            raise HTTPException(404, f"model {req.model!r} not found")
        pieces, prompt_tokens = backend.generate(
            [m.model_dump() for m in req.messages], req.max_tokens, req.temperature
        )
        cid, created = f"chatcmpl-{uuid.uuid4().hex[:12]}", int(time.time())
        finish = "length" if len(pieces) >= req.max_tokens else "stop"
        if req.stream:

            def events() -> Iterator[str]:
                for i, p in enumerate(pieces):
                    delta = {"role": "assistant", "content": p} if i == 0 else {"content": p}
                    chunk = {
                        "id": cid,
                        "object": "chat.completion.chunk",
                        "created": created,
                        "model": backend.name,
                        "choices": [{"index": 0, "delta": delta, "finish_reason": None}],
                    }
                    yield f"data: {json.dumps(chunk)}\n\n"
                end = {
                    "id": cid,
                    "object": "chat.completion.chunk",
                    "created": created,
                    "model": backend.name,
                    "choices": [{"index": 0, "delta": {}, "finish_reason": finish}],
                }
                yield f"data: {json.dumps(end)}\n\ndata: [DONE]\n\n"

            return StreamingResponse(events(), media_type="text/event-stream")
        return {
            "id": cid,
            "object": "chat.completion",
            "created": created,
            "model": backend.name,
            "choices": [
                {
                    "index": 0,
                    "message": {"role": "assistant", "content": "".join(pieces).strip()},
                    "finish_reason": finish,
                }
            ],
            "usage": {
                "prompt_tokens": prompt_tokens,
                "completion_tokens": len(pieces),
                "total_tokens": prompt_tokens + len(pieces),
            },
        }

    return app


def app_from_env() -> FastAPI:
    return create_app(HFBackend())
