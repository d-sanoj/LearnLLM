"""FastAPI routes for the image generation job API."""

from __future__ import annotations

import asyncio
import base64
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from imagesvc.jobs import MAX_SIZE, MAX_STEPS, Generator, Job, JobQueue


class JobRequest(BaseModel):
    prompt: str = Field(min_length=1, max_length=500)
    seed: int = 0
    steps: int = Field(default=20, ge=1, le=MAX_STEPS)
    size: int = Field(default=512, ge=64, le=MAX_SIZE, multiple_of=64)


def create_app(generate: Generator, model: str = "fake", start_worker: bool = True) -> FastAPI:
    jq = JobQueue(generate, model)

    @asynccontextmanager
    async def lifespan(_: FastAPI) -> AsyncIterator[None]:
        task = asyncio.create_task(jq.worker()) if start_worker else None
        yield
        if task:
            task.cancel()

    app = FastAPI(title="imagesvc", lifespan=lifespan)
    app.state.jobs = jq

    @app.post("/jobs", status_code=202)
    async def submit(req: JobRequest) -> dict[str, str | None]:
        job = jq.submit(Job(prompt=req.prompt, seed=req.seed, steps=req.steps, size=req.size))
        return {"id": job.id, "status": job.status, "error": job.error}

    @app.get("/jobs/{job_id}")
    async def status(job_id: str) -> dict[str, str | None]:
        job = jq.jobs.get(job_id)
        if job is None:
            raise HTTPException(404, "unknown job")
        image = base64.b64encode(job.png).decode() if job.png else None
        return {"id": job.id, "status": job.status, "error": job.error, "png_base64": image}

    return app
