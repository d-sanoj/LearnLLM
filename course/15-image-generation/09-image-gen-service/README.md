# Image generation as a service

Module 15 · Image Generation · lesson 9 of 9

**Goal.** Async job API, queue, safety filter hook, provenance metadata and cost notes.

## Serving image generation

Image generation takes seconds to minutes per request, so a service should not hold an HTTP request open while it runs. The usual shape is an **asynchronous job API**:

1. `POST /jobs` validates the request, runs a **safety filter** on the prompt and returns `202` with a job id.
2. A worker pulls jobs from a **queue** and generates images (GPU workers in production).
3. `GET /jobs/{id}` returns the status (`queued`, `running`, `done`, `failed`, `rejected`) and, when done, the result.

**Provenance.** Generated images should carry metadata saying they are AI-generated. The **C2PA** standard (Coalition for Content Provenance and Authenticity, formed February 2021) defines signed manifests embedded in files; this lesson writes a simpler unsigned record (model, seed, steps, prompt hash, timestamp) into the PNG text chunks, which is a starting point and not a substitute for signed C2PA credentials.

**Cost.** Cost scales with steps × resolution × images. Typical controls: cap steps and size, limit images per request, per-user quotas, and cache results by `(prompt, seed, settings)`.

## Code

`imagesvc/jobs.py` holds the job store, an `asyncio.Queue` worker, a pluggable `generate` callable and a keyword safety hook. `imagesvc/app.py` exposes the FastAPI routes. Tests use a fake generator that draws a coloured PNG, so they run instantly; the real tiny pipeline can be plugged in the same way.

## Exercises

1. Add a per-client quota (jobs per minute) and return `429` when exceeded.
2. Plug in the tiny Stable Diffusion pipeline from lesson 7 as the generator.

## Run it

```bash
cd course/15-image-generation
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 09-image-gen-service
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- C2PA (2021)
