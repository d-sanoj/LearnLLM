from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Annotated

import httpx
from fastapi import BackgroundTasks, Depends, FastAPI, Request


class KeywordModel:
    loads = 0

    def __init__(self) -> None:
        KeywordModel.loads += 1  # pretend this is an expensive model load
        self.closed = False

    def predict(self, text: str) -> str:
        return "access" if "password" in text.lower() else "general"


AUDIT_LOG: list[str] = []
EVENTS: list[str] = []


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    app.state.model = KeywordModel()
    app.state.http = httpx.AsyncClient(timeout=10.0)
    EVENTS.append("startup")
    yield
    await app.state.http.aclose()
    app.state.model.closed = True
    EVENTS.append("shutdown")


app = FastAPI(lifespan=lifespan)


def get_model(request: Request) -> KeywordModel:
    model: KeywordModel = request.app.state.model
    return model


def write_audit(text: str, label: str) -> None:
    AUDIT_LOG.append(f"{label}: {text[:40]}")


@app.post("/classify")
def classify(
    text: str, model: Annotated[KeywordModel, Depends(get_model)], tasks: BackgroundTasks
) -> dict[str, str]:
    label = model.predict(text)
    tasks.add_task(write_audit, text, label)
    return {"label": label}
