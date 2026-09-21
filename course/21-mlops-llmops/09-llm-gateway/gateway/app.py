"""OpenAI-style gateway endpoint with routing, fallback, budgets and caching."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from fastapi import FastAPI, Header, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from gateway.policies import (
    ROUTES,
    BudgetExceeded,
    ExactCache,
    Ledger,
    RetryableProviderError,
    cost,
)

Provider = Callable[
    [str, list[dict[str, str]], float], dict[str, Any]
]  # deployment, messages, temperature


class ChatRequest(BaseModel):
    model: str
    messages: list[dict[str, str]]
    temperature: float = 0.0


def create_app(
    providers: dict[str, Provider], ledger: Ledger, cache: ExactCache | None = None
) -> FastAPI:
    app = FastAPI(title="llm-gateway")
    cache = cache or ExactCache()

    @app.post("/v1/chat/completions")
    def chat(req: ChatRequest, x_tenant: str = Header()) -> JSONResponse:
        if req.model not in ROUTES:
            raise HTTPException(404, f"unknown model {req.model}")
        try:
            ledger.check(x_tenant)
        except BudgetExceeded as exc:
            raise HTTPException(429, str(exc)) from exc
        key = ExactCache.key(x_tenant, req.model, req.messages)
        if req.temperature == 0 and (hit := cache.get(key)):
            return JSONResponse(
                hit["body"],
                headers={"x-deployment": hit["deployment"], "x-cache": "hit", "x-cost-usd": "0"},
            )
        errors = []
        for deployment in ROUTES[req.model]:
            call = providers.get(deployment)
            if call is None:
                continue
            try:
                result = call(deployment, req.messages, req.temperature)
            except RetryableProviderError as exc:
                errors.append(f"{deployment}: {exc}")
                continue
            usage = result["usage"]
            spend = cost(deployment, usage["prompt_tokens"], usage["completion_tokens"])
            ledger.charge(x_tenant, spend)
            body = {
                "object": "chat.completion",
                "model": req.model,
                "choices": [
                    {
                        "index": 0,
                        "message": {"role": "assistant", "content": result["text"]},
                        "finish_reason": "stop",
                    }
                ],
                "usage": usage,
            }
            if req.temperature == 0:
                cache.set(key, {"body": body, "deployment": deployment})
            return JSONResponse(
                body,
                headers={
                    "x-deployment": deployment,
                    "x-cache": "miss",
                    "x-cost-usd": f"{spend:.6f}",
                },
            )
        raise HTTPException(503, {"message": "all deployments failed", "errors": errors})

    return app
