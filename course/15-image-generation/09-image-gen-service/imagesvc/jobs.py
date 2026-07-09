"""Job store, queue worker, safety hook and provenance metadata."""

from __future__ import annotations

import asyncio
import hashlib
import io
import time
import uuid
from collections.abc import Callable
from dataclasses import dataclass, field

from PIL import Image
from PIL.PngImagePlugin import PngInfo

Generator = Callable[[str, int, int, int], Image.Image]  # prompt, seed, steps, size
BLOCKLIST = ("gore", "nude", "real person")
MAX_STEPS, MAX_SIZE = 50, 1024


@dataclass
class Job:
    prompt: str
    seed: int = 0
    steps: int = 20
    size: int = 512
    id: str = field(default_factory=lambda: uuid.uuid4().hex)
    status: str = "queued"
    error: str | None = None
    png: bytes | None = None


def safety_check(prompt: str) -> str | None:
    low = prompt.lower()
    for word in BLOCKLIST:
        if word in low:
            return f"prompt blocked by safety filter: {word!r}"
    return None


def provenance_png(img: Image.Image, job: Job, model: str) -> bytes:
    meta = PngInfo()
    meta.add_text("ai_generated", "true")
    meta.add_text("model", model)
    meta.add_text("seed", str(job.seed))
    meta.add_text("steps", str(job.steps))
    meta.add_text("prompt_sha256", hashlib.sha256(job.prompt.encode()).hexdigest())
    meta.add_text("created", str(int(time.time())))
    buf = io.BytesIO()
    img.save(buf, format="PNG", pnginfo=meta)
    return buf.getvalue()


class JobQueue:
    def __init__(self, generate: Generator, model: str = "fake") -> None:
        self.generate = generate
        self.model = model
        self.jobs: dict[str, Job] = {}
        self.queue: asyncio.Queue[str] = asyncio.Queue()

    def submit(self, job: Job) -> Job:
        self.jobs[job.id] = job
        reason = safety_check(job.prompt)
        if reason:
            job.status, job.error = "rejected", reason
        else:
            self.queue.put_nowait(job.id)
        return job

    async def run_one(self) -> None:
        job = self.jobs[await self.queue.get()]
        job.status = "running"
        try:
            img = await asyncio.to_thread(self.generate, job.prompt, job.seed, job.steps, job.size)
            job.png, job.status = provenance_png(img, job, self.model), "done"
        except Exception as exc:  # noqa: BLE001 - report any generator failure on the job
            job.status, job.error = "failed", str(exc)
        finally:
            self.queue.task_done()

    async def worker(self) -> None:
        while True:
            await self.run_one()
