# Containers for the platform

Module 23 · Capstone: AI Support Platform · lesson 17 of 22

**Goal.** Production Dockerfile and compose; static validation on this box.

## One image, every environment

Module 17 covered containers; the capstone gets a production image and a local stack:

- **`docker/Dockerfile`:** a multi-stage build. The build stage installs the project into a virtual environment with **uv** (CPU wheels for PyTorch); the runtime stage copies only that environment and the files needed at run time, runs as a **non-root user**, declares a **HEALTHCHECK** against `/healthz`, and starts uvicorn with the `create_app` factory. Base images are pinned to exact tags.
- **`docker/compose.yaml`:** the API plus Prometheus scraping `/metrics` (lesson 12), with configuration through `SP_*` environment variables and a named volume for the SQLite database. Secrets come from an untracked `.env` file, never from the compose file.

**Images are not built on this box** (no container runtime), so `tests/test_docker_files.py` validates the files statically: pinned bases, non-root user, health check, exposed port matching the app, the uvicorn command pointing at a real factory, every `COPY` source existing in the build context, and compose services referencing the Dockerfile with health checks and no literal secrets. CI builds the image for real (lesson 18).

Build and run locally where Docker is available:

```bash
cd course/23-capstone/project
docker compose -f docker/compose.yaml up --build
```

## Exercises

1. Add a `worker` service from the same image that processes ingestion jobs.
2. Measure the image size and remove anything the runtime stage does not need.

## Run it

```bash
cd course/23-capstone/project
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -e '.[dev]'
make check     # ruff + mypy + pytest
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Docker (2013), Compose Spec (2020)
- Care: Images are not built in this repository's CI.
